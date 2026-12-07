import {Component,inject,DestroyRef,signal,computed} from '@angular/core';
import {bootstrapApplication} from '@angular/platform-browser';
import {HttpClient,provideHttpClient} from '@angular/common/http';
import {BehaviorSubject,timer,switchMap,catchError,EMPTY} from 'rxjs';
import {takeUntilDestroyed} from '@angular/core/rxjs-interop';
interface Alert{_id:string;site:string;power:number;severity:string;status:string;history:{at:string;action:string}[]}
@Component({selector:'app-root',standalone:true,template:`
<header><h1>EnergyPulse</h1><p>Supervision de micro-réseaux · données fictives</p></header>
<main><section class="kpi"><article>Sites affichés <strong>{{alerts().length}}</strong></article><article>Puissance cumulée <strong>{{power()}} kW</strong></article><article>Alertes critiques ouvertes <strong>{{critical()}}</strong></article></section>
<label>Gravité <select (change)="filter($event)"><option value="">Toutes</option><option>normal</option><option>warning</option><option>critical</option></select></label>
@if(error()){<p role="alert">{{error()}}</p>}
@for(a of alerts();track a._id){<article class="item"><div><b>{{a.site}}</b><p>{{a.power}} kW · {{a.severity}} · {{a.status}}</p></div><button [disabled]="a.status!=='open'" (click)="ack(a)">Acquitter</button><details><summary>Historique</summary>@for(h of a.history;track $index){<p>{{h.at}} — {{h.action}}</p>}</details></article>}
</main>`,styles:[`:host{display:block;font:16px system-ui;color:#17283d;background:#f2f6fa;min-height:100vh}header{background:#12304a;color:white;padding:24px}main{max-width:1000px;margin:auto;padding:20px}.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}.kpi article,.item{background:white;border:1px solid #d5e0e9;border-radius:12px;padding:18px;margin:12px 0}strong{display:block;font-size:26px}.item{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}button,select{padding:10px;border:1px solid #bbc9d7;border-radius:6px}button{background:#174d78;color:white}button:disabled{opacity:.5}`]})
class App{
 private http=inject(HttpClient);private destroy=inject(DestroyRef);private severity=new BehaviorSubject('');
 alerts=signal<Alert[]>([]);error=signal('');
 power=computed(()=>this.alerts().reduce((s,a)=>s+a.power,0));critical=computed(()=>this.alerts().filter(a=>a.severity==='critical'&&a.status==='open').length);
 constructor(){this.severity.pipe(switchMap(s=>timer(0,10000).pipe(switchMap(()=>this.http.get<Alert[]>('/api/alerts',{params:{severity:s}}).pipe(catchError(()=>{this.error.set('API indisponible');return EMPTY;}))))),takeUntilDestroyed(this.destroy)).subscribe(a=>{this.alerts.set(a);this.error.set('');});}
 filter(e:Event){this.severity.next((e.target as HTMLSelectElement).value);}
 ack(a:Alert){this.http.patch<Alert>('/api/alerts/'+a._id+'/ack',{}).pipe(takeUntilDestroyed(this.destroy)).subscribe({next:()=>this.severity.next(this.severity.value),error:()=>this.error.set('Acquittement impossible')});}
}
bootstrapApplication(App,{providers:[provideHttpClient()]}).catch(console.error);
