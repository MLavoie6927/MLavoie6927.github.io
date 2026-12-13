// Professional exercises use deterministic synthetic time and the existing scenario engine.
import {labs,startLab,run,progress} from './engine.js';
import {lessons} from '../data/lessons.js';
import {examTracks} from '../data/professional.js';
const specs=[
['junior','Junior administrator',[['dns',1,10],['print',3,60],['disk',2,30]]],
['intermediate','Intermediate administrator',[['compound-data',1,15],['cmdb',3,90],['sync',2,45]]],
['senior','Senior infrastructure engineer',[['compound-region',1,10],['compound-rack',2,45],['migration',3,90]]],
['lead','Lead administrator / on-call',[['compound-handoff',1,10],['parser',2,40],['runbook',3,90]]]
];
export const shiftProfiles=specs.map(([id,name,items])=>({id,name,items:items.map(([lab,priority,sla],i)=>({id:i+1,lab,priority,sla,title:labs.find(l=>l.id===lab).title}))}));
export const newShift=id=>{const p=shiftProfiles.find(x=>x.id===id);if(!p)throw Error('Unknown shift');return {version:1,profile:id,minute:0,active:null,sim:null,output:[],incidents:p.items.map(x=>({...x,status:'Open',ack:null,closed:null})),orderErrors:0,commands:0,rejected:0}};
export function chooseIncident(state,id){const s=structuredClone(state);if(s.active!==null)throw Error('Complete the active incident before selecting another');const i=s.incidents.find(x=>x.id===id&&x.status==='Open');if(!i)throw Error('Incident unavailable');if(i.priority!==Math.min(...s.incidents.filter(x=>x.status==='Open').map(x=>x.priority)))s.orderErrors++;s.minute++;i.ack=s.minute;i.status='Investigating';s.active=id;s.sim=startLab(i.lab);s.output=['Synthetic incident started: '+i.title];return s}
export function shiftCommand(state,command){if(state.active===null||!state.sim)throw Error('Choose an incident first');const s=structuredClone(state);const r=run(s.sim,command);s.minute+=2;s.commands++;if(!r.ok)s.rejected++;s.sim=r.state;s.output=[...s.output,'> '+String(command).slice(0,200),String(r.output)].slice(-40);if(progress(s.sim).passed){const item=s.incidents.find(x=>x.id===s.active);item.status='Validated';item.closed=s.minute;s.active=null;s.sim=null;s.output.push('Recovery verified; incident closed in the exercise.')}return s}
export function shiftSummary(s){const completed=s.incidents.filter(x=>x.status==='Validated').length,onTime=s.incidents.filter(x=>x.ack!==null&&x.ack<=x.sla).length;return {completed,onTime,total:s.incidents.length,finished:completed===s.incidents.length,priorityErrors:s.orderErrors,rejected:s.rejected,minutes:s.minute}}
// Stable original-question selection, spread across modules. Different forms rotate source pool.
export function buildExam(track,form=0,count=20){const t=examTracks.find(x=>x.id===track);if(!t||!Number.isInteger(form)||form<0||form>100||!Number.isInteger(count)||count<1||count>60)throw Error('Invalid exam selection');const pool=lessons.filter(l=>l.milestone>=t.from&&l.milestone<=t.to);const n=Math.min(count,pool.length),start=form%pool.length;return Array.from({length:n},(_,i)=>pool[(start+Math.floor(i*pool.length/n))%pool.length].id)}
export function gradeExam(ids,answers){if(!Array.isArray(ids)||!ids.length||new Set(ids).size!==ids.length)throw Error('Invalid exam');const result=ids.map(id=>{const l=lessons.find(x=>x.id===id);if(!l)throw Error('Unknown question');const answer=answers[id];return {id,answered:l.choices.includes(answer),correct:answer===l.correct}});return {correct:result.filter(x=>x.correct).length,answered:result.filter(x=>x.answered).length,total:result.length,score:Math.round(100*result.filter(x=>x.correct).length/result.length),result}}
