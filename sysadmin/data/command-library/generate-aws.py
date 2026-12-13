"""Build-time only: extract AWS API-backed CLI templates from installed Botocore service models.
No network access, cloud credentials, API calls, or runtime Python dependencies.
"""
import json,re,html,collections
from pathlib import Path
import botocore,botocore.session
from botocore import xform_name
from html.parser import HTMLParser
class Plain(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=True); self.parts=[]
    def handle_data(self,d): self.parts.append(d)
    def handle_starttag(self,t,a):
        if t in ('p','li','br','div'): self.parts.append(' ')
    def handle_endtag(self,t):
        if t in ('p','li','div'): self.parts.append(' ')
def text(s):
    p=Plain();p.feed(s or '');return ' '.join(''.join(p.parts).split())
# Deliberately omit runtime/inference, identity credential retrieval, secret payloads,
# customer content, account recovery and services with ambiguous CLI customization.
exclude_services=set('s3 s3control s3outposts s3tables s3vectors s3files sts sso sso-oidc cognito-identity cognito-idp cognito-sync iam-rolesanywhere rolesanywhere identitystore signin account billingconductor chime-sdk-messaging chime-sdk-meetings chime-sdk-voice chime-sdk-media-pipelines connect-contact-lens connectcampaigns connectcampaignsv2 comprehendmedical healthlake healthimaging medical-imaging healthomics lex-runtime lexv2-runtime bedrock-runtime bedrock-agent-runtime bedrock-agentcore bedrock-data-automation-runtime sagemaker-runtime sagemaker-runtime-http2 sagemaker-edge sagemaker-featurestore-runtime kinesis-video-media kinesis-video-archived-media kinesis-video-signaling kinesis-video-webrtc-storage polly transcribe-streaming translate qbusiness qapps qconnect mailmanager workmailmessage ses sesv2 secretsmanager kms cloudhsm cloudhsmv2 payment-cryptography-data payment-cryptography accessanalyzer appconfigdata apigatewaymanagementapi iot-data iot-jobs-data iotdeviceadvisor iotsecuretunneling ecr-public marketplace-agreement marketplace-catalog marketplace-deployment marketplace-entitlement meteringmarketplace marketplacecommerceanalytics marketplace-reporting supportapp support cases connect customer-profiles pinpoint pinpoint-email pinpoint-sms-voice pinpoint-sms-voice-v2 sms-voice'.split())
exclude_ops=re.compile(r'(password|secret|credential|token|privatekey|publickey|accesskey|session|login|signingkey|keymaterial|saml|oidc|certificatebody|certificatechain|certificateauthoritycertificate|authorization|presigned|download|export|artifact|attachment|message|conversation|contact|customer|personal|profile|userattribute|email|phone|transcript|recording|content|body|payload|document|object|datafile|queryresult|queryexecution|invocation|rawdata|deviceauth|fingerprint|recoverypointrestoremetadata|streamrecord|records|vaultaccesspolicy|policyversion|policyresponse|console|encryptionkey|parameter|datakey|keypair|configurationprofile|repositoryfile|filecontent|clustercredentials|connectioncredentials|workforce|identitypool|identityprovider|apikey|apiaccess|apipassword|securitytoken|authconfig|federation|accesspointpolicy|sessionlog|debug|diagnosticreport)',re.I)
# A few operation names include a status-query prefix but have special semantics.
exclude_exact={'GetFederationToken','GetSessionToken','GetCallerIdentity','GetAuthorizationToken','GetSecretValue','GetRandomPassword','GetPasswordData','GetObject','GetObjectTorrent','GetMetricData','GetMetricStatistics','GetQueryResults','GetLogEvents','GetLogRecord','GetLogObject','GetExecutionHistory','GetFunction','GetFunctionConfiguration','GetEnvironment','GetConnection','GetConnectionDetails','GetJobOutput','GetMedia','GetMediaForFragmentList','GetClip','GetSampledRequests','GetFinding','GetFindings','GetFindingsV2','GetUsage','GetCostAndUsage','GetCostAndUsageWithResources','GetCostForecast','GetUsageForecast','GetResourcePolicy','GetPolicy','GetBucketPolicy'}
# Relevant service routing. Unmapped services are categorized as broader AWS reference,
# not advertised as individually taught by a lesson.
route={}
for mods,names in [([41,45],'ec2 autoscaling application-autoscaling lightsail compute-optimizer servicequotas imagebuilder savingsplans'),([41,26,28,29,30],'directconnect networkmanager vpc-lattice ec2 elb elbv2 route53resolver'),([41,27],'route53 route53domains'),([41,47,48,50],'eks'),([41,46],'ecs ecr'),([41,53],'cloudfront elb elbv2 globalaccelerator'),([41,51,52,54],'elasticbeanstalk apprunner lambda appmesh'),([41,55],'sqs sns mq kafka kinesis events pipes stepfunctions'),([41,56,57,58,59,60],'rds redshift redshift-serverless docdb neptune dynamodb dax elasticache memorydb timestream-write timestream-query'),([41,31,33,34,35],'efs fsx storagegateway'),([41,61,63],'workspaces workspaces-web workmail appstream'),([41,65,67,69,70],'ssm inspector2 securityhub guardduty macie2 detective iam sso-admin'),([41,68],'acm acm-pca'),([41,71,72,73,74],'cloudwatch logs cloudtrail xray amp grafana application-signals application-insights synthetics'),([41,79,80],'cloudformation cloudcontrol codebuild codepipeline codedeploy codecommit codeartifact codeconnections'),([41,81,82,84,85],'backup backup-gateway drs resiliencehub'),([41,44,87,90],'organizations controltower servicecatalog migrationhub mgn dms license-manager resource-groups config'),([41,45,84],'ce budgets pricing billing bcm-data-exports bcm-recommended-actions'),([41,89],'iot iotsitewise greengrass batch pcs deadline emr emr-serverless sagemaker')]:
    for service in names.split(): route[service]=sorted(set(route.get(service,[])+mods))
sess=botocore.session.get_session(); out=[]; counts=collections.Counter()
for service in sess.get_available_services():
    if service in exclude_services or service.endswith('-runtime'): continue
    model=sess.get_service_model(service)
    for name in sorted(model.operation_names):
        if not name.startswith(('List','Describe','Get')) or name in exclude_exact or exclude_ops.search(name): continue
        op=model.operation_model(name)
        if op.has_streaming_input or op.has_streaming_output or op.has_event_stream_input or op.has_event_stream_output: continue
        inp=op.input_shape; fields=inp.members if inp else {}; required=list(inp.required_members) if inp else []
        if any(getattr(shape,'serialization',{}).get('eventstream') for shape in fields.values()): continue
        # Templates carry required fields, data types and optional fields; they are not claims of tested live execution.
        cli=xform_name(name,'-'); base=f'aws {service} {cli}'; command=base+(' --cli-input-json file://request.json' if required else '')
        doc=text(op.documentation)
        # Use operation names rather than reproducing service documentation. The first sentence is used
        # only to derive a local description when it clearly adds meaning; source points to the CLI reference.
        phrase=re.sub(r'(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])',' ',name)
        action,_,resource=phrase.partition(' ')
        resource=resource or name
        purpose={'List':'Enumerate','Describe':'Inspect detailed metadata for','Get':'Retrieve information about'}[action]+' '+resource+' using '+model.service_name+'.'
        # Local API docs are an installed redistributable metadata source. Include a compact excerpt, not copied long passages.
        sentence=re.split(r'(?<=[.!?])\s+',doc,maxsplit=1)[0][:240].strip()
        if sentence and len(sentence)>15 and not sentence.startswith(('Warning','Note','Important','This action is no longer')): purpose+=' API model: '+sentence
        out.append({'syntax':command,'area':'AWS / '+service,'title':purpose,'note':'AWS CLI operation template inferred from the installed SDK API model; verify local CLI help, supported region, required identifiers, permissions, cost and data sensitivity before use. No AWS request is issued by ATLAS.','modules':route.get(service,[41]),'source':f'https://docs.aws.amazon.com/cli/latest/reference/{service}/{cli}.html','family':base,'origin':'AWS API model template','version':f'Botocore {botocore.__version__} / API {model.api_version}','required':[{ 'name':k,'type':fields[k].type_name} for k in required],'optional':[{ 'name':k,'type':v.type_name} for k,v in fields.items() if k not in required],'help':base+' help','template':True})
        counts[service]+=1
root=Path(__file__).resolve().parent
(root/'aws-models.js').write_text('// Generated from installed Botocore service models. No live API calls.\nexport const awsTemplates='+json.dumps(out,ensure_ascii=True,separators=(',',':'))+';\n')
print(len(out),'templates across',len(counts),'services')
print(counts.most_common(12))
