# Optional development-only test; Python is not an application runtime dependency.
# Run npm run serve separately, install playwright and its Chromium locally, then run this file.
import os
from playwright.sync_api import sync_playwright
base=os.environ.get('ATLAS_URL','http://127.0.0.1:8080/')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--no-proxy-server'])
    page=browser.new_page(viewport={'width':1440,'height':1000})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(base)
    page.get_by_role('heading',name='Enterprise operations academy').wait_for()
    for provider, title in [('azure','Microsoft Azure Studio'),('google','Google Cloud Studio')]:
        page.goto(base+'#'+provider+'-studio');page.get_by_role('heading',name=title,exact=True).wait_for()
        page.locator('.cloud-hero .browse-all').click();assert page.locator('#glossaryProvider').input_value()==provider
    page.goto(base+'#command-glossary?provider=');page.get_by_role('heading',name='Command Glossary',exact=True).wait_for()
    assert page.locator('.command-card').count()==30
    page.locator('#glossaryQuery').fill('Get-LabIdentity');page.locator('#glossaryModule').select_option('20');page.locator('#glossaryKind').select_option('simulator-only');page.locator('#glossaryFilter button.primary').click()
    assert page.locator('.command-card').count()==1 and 'Get-LabIdentity' in page.locator('.command-card h3').inner_text()
    page.locator('[data-action=glossaryreset]').click();page.locator('[data-action=glossarynext]').click();assert 'page 2 of' in page.locator('#glossaryCount').inner_text()
    page.goto(base+'#command-glossary?query=Get-LabIdentity');assert page.locator('.command-card').count()==1
    page.locator('[data-action=commandsave]').click();assert page.locator('[data-action=commandsave]').get_attribute('aria-pressed')=='true'
    page.goto(base+'#command-study');page.locator('[data-action=studyreveal]').click();assert page.get_by_text('Open complete reference').is_visible()
    page.goto(base+'#command-glossary?module=41');assert page.locator('.command-card').count()==30
    page.locator('#glossaryPage').fill('3');page.locator('#glossaryJump button').click();assert 'page 3 of' in page.locator('#glossaryCount').inner_text()
    page.goto(base+'#m27');page.get_by_role('heading',name='Commands used in this section').wait_for();assert 'Get-DhcpServerv4Scope' in page.locator('.command-panel').inner_text()
    page.goto(base+'#m6-1');page.get_by_text('Explicitly mentioned in this lesson',exact=True).wait_for()
    page.locator('#search').fill('Kerberos');page.locator('#searchForm button').click()
    page.get_by_role('heading',name='Search results').wait_for()
    assert page.get_by_text('Kerberos and NTLM',exact=True).count()>0
    page.goto(base+'#m6-1');page.get_by_role('heading',name='Instruction sets and registers').wait_for()
    page.get_by_role('button',name='Bookmark lesson').click()
    page.get_by_label('Instruction set and ABI').check();page.get_by_role('button',name='Check answer').click()
    assert 'Correct' in page.locator('#feedback').inner_text()
    page.wait_for_timeout(250);page.reload();page.get_by_role('button',name='Remove bookmark').wait_for()
    assert page.get_by_text('Completed',exact=True).count()>0
    page.goto(base+'#labs');page.locator('#command').wait_for()
    for cmd in ['Get-Service -Name DNS','Start-Service -Name DNS','Resolve-DnsName portal.atlas.test']:
        page.locator('#command').fill(cmd);page.locator('#terminal button').click()
    assert 'Passed' in page.locator('main').inner_text()
    page.locator('#command').fill('<script>alert(1)</script>');page.locator('#terminal button').click()
    assert 'Unsupported command' in page.locator('#terminalOutput').inner_text()
    assert page.locator('#terminalOutput script').count()==0
    page.wait_for_timeout(250);page.reload();page.locator('#command').wait_for()
    assert 'Passed' in page.locator('main').inner_text()
    page.goto(base+'#engineering');page.locator('#memForm button').click();assert '83.3%' in page.locator('#memResult').inner_text()
    page.locator('#pcieForm button').click();assert '31.508' in page.locator('#pcieResult').inner_text()
    page.goto(base+'#capacity');page.locator('#subnetForm button').click();assert '192.0.2.64' in page.locator('#subnetResult').inner_text()
    page.locator('#raidForm button').click();assert 'usable: 24' in page.locator('#raidResult').inner_text()
    page.locator('#vmForm button').click();assert 'admitted: true' in page.locator('#vmResult').inner_text()
    page.goto(base+'#m48');page.get_by_role('heading',name='Kubernetes workloads and services',exact=True).wait_for()
    page.goto(base+'#cloudtools');page.locator('#costCalc button').click();assert 'total: 287.8' in page.locator('#costOut').inner_text()
    page.locator('#podsCalc button').click();assert 'nMinusOne: 28' in page.locator('#podsOut').inner_text()
    page.locator('#restoreCalc button').click();assert 'withinRto: true' in page.locator('#restoreOut').inner_text()
    page.goto(base+'#labs');page.locator('#labSelect').select_option('kubesvc')
    for cmd in ['kubectl get endpointslices -n atlas','Repair-LabServiceSelector','Test-LabKubeService']:
        page.locator('#command').fill(cmd);page.locator('#terminal button').click()
    assert 'Passed' in page.locator('main').inner_text()
    page.goto(base+'#servicechain');page.get_by_role('heading',name='Application dependency studio').wait_for()
    assert 'No open dependency alerts' in page.locator('main').inner_text()
    page.goto(base+'#m64');page.get_by_role('heading',name='Endpoint enrollment and device compliance',exact=True).wait_for()
    page.goto(base+'#opstools');page.locator('#sloCalc button').click();assert 'remainingFailures: 20' in page.locator('#sloOut').inner_text()
    page.locator('#retentionCalc button').click();assert 'provisionedGB: 4500' in page.locator('#retentionOut').inner_text()
    page.locator('#rolloutCalc button').click();assert 'pilotDevices: 125' in page.locator('#rolloutOut').inner_text()
    page.goto(base+'#labs');page.locator('#labSelect').select_option('parser')
    for cmd in ['Get-LabLogPipeline','Restore-LabLogParser','Test-LabIndexedEvent']:
        page.locator('#command').fill(cmd);page.locator('#terminal button').click()
    assert 'Passed' in page.locator('main').inner_text()
    page.goto(base+'#noc');page.get_by_role('heading',name='Security & NOC console',exact=True).wait_for()
    assert 'No degraded operations' in page.locator('main').inner_text()
    page.goto(base+'#m81');page.get_by_role('heading',name='Backup design and retention',exact=True).wait_for()
    page.goto(base+'#recoverytools');page.locator('#backupsizeCalc button').click();assert 'provisionedGB: 8750' in page.locator('#backupsizeOut').inner_text()
    page.locator('#recoverwindowCalc button').click();assert 'meetsBoth: true' in page.locator('#recoverwindowOut').inner_text()
    page.goto(base+'#labs');page.locator('#labSelect').select_option('compound-region')
    for cmd in ['Get-Service -Name DNS','Start-Service -Name DNS','Resolve-DnsName portal.atlas.test','Inspect-LabRegionalDependencies','Activate-LabRecoveryRegion','Test-LabRegionalTransaction']:
        page.locator('#command').fill(cmd);page.locator('#terminal button').click()
    assert 'Passed' in page.locator('main').inner_text()
    page.goto(base+'#recoveryconsole');page.get_by_role('heading',name='Disaster recovery command center',exact=True).wait_for()
    page.goto(base+'#shifts');page.locator('[data-action="shiftstart"][data-id="junior"]').click()
    page.locator('[data-action="shiftchoose"][data-id="1"]').click()
    for cmd in ['Get-Service -Name DNS','Start-Service -Name DNS','Resolve-DnsName portal.atlas.test']:
        page.locator('#shiftCommand').fill(cmd);page.locator('#shiftForm button').click()
    assert 'Validated' in page.locator('main').inner_text()
    page.goto(base+'#exams');page.locator('#examStart button').click();page.locator('#examAnswer input').first.check();page.locator('#examAnswer button').click()
    assert 'Practice result' in page.locator('main').inner_text()
    page.goto(base+'#projects');page.locator('input[data-capstone]').first.check();assert page.locator('input[data-capstone]').first.is_checked()
    page.goto(base+'#engineering');page.locator('#theme').click();assert 'light' in page.locator('body').get_attribute('class')
    page.wait_for_timeout(250);page.reload();page.locator('#memForm').wait_for();assert 'light' in page.locator('body').get_attribute('class')
    page.set_viewport_size({'width':390,'height':844});page.locator('#navToggle').click();assert page.locator('#sidebar').is_visible()
    page.locator('#sidebar details').filter(has_text='Active Directory & identity').locator('summary').click();page.locator('#sidebar a[href="#m20"]').click();page.get_by_role('heading',name='Entra & hybrid identity').wait_for()
    assert not page.locator('#sidebar').is_visible();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert not errors,errors
    browser.close()
    print('Browser smoke test passed')
