import argparse,csv,io,sqlite3
from pathlib import Path
from openpyxl import Workbook
from openpyxl.chart import BarChart,Reference
from openpyxl.worksheet.table import Table,TableStyleInfo
from openpyxl.formatting.rule import ColorScaleRule

FIELDS=['project','sector','month','plan','actual','days_late']
def fixture():
    rows=[]
    for i in range(1,13):
        for m in range(1,7):
            plan=10000+i*720+m*100
            rows.append([f'P{i:02}', ['Infra','Services','IT'][i%3],f'2027-{m:02}',plan,plan+(i-m)*150,max(0,(i-m)%8-2)])
    return rows+[rows[0],['P03','Infra','2027-13',1,2,0],['P04','Services','2027-07',-1,2,0],['P99','Infra','2027-01',1,'x',0],['P01','Infra','2027-07',1,2,0]]

def build(rows):
    db=sqlite3.connect(':memory:')
    db.executescript("""
    PRAGMA foreign_keys=ON;
    CREATE TABLE bronze(line INTEGER PRIMARY KEY, project TEXT, sector TEXT, month TEXT, plan TEXT, actual TEXT, days_late TEXT);
    CREATE TABLE rejects(line INTEGER PRIMARY KEY REFERENCES bronze, reason TEXT NOT NULL);
    CREATE TABLE silver(project TEXT, sector TEXT, month TEXT, plan INT, actual INT, days_late INT, PRIMARY KEY(project,month));
    CREATE TABLE dim_project(project TEXT PRIMARY KEY, sector TEXT NOT NULL);
    CREATE TABLE dim_month(month TEXT PRIMARY KEY);
    CREATE TABLE fact(project TEXT REFERENCES dim_project, month TEXT REFERENCES dim_month, plan INT, actual INT, days_late INT, PRIMARY KEY(project,month));
    CREATE VIEW kpi AS SELECT sector,month,count(*) AS snapshots,sum(plan) AS budget,sum(actual) AS actual,sum(actual-plan) AS variance,sum(days_late>0) AS late FROM fact JOIN dim_project USING(project) GROUP BY sector,month;
    """)
    from datetime import date
    sectors={}
    for n,row in enumerate(rows,1):
        db.execute('INSERT INTO bronze VALUES (?,?,?,?,?,?,?)',(n,*row))
        p,s,m,a,b,d=row
        reason=None
        try:
            if date.fromisoformat(m+'-01').isoformat()[:7] != m: raise ValueError()
            a,b,d=map(lambda x:int(str(x)), (a,b,d))
            if min(a,b,d)<0 or not p or not s: raise ValueError()
        except (ValueError,TypeError):
            reason='invalid value'
        if reason is None:
            if p in sectors and sectors[p]!=s: reason='inconsistent sector'
            elif db.execute('SELECT 1 FROM silver WHERE project=? AND month=?',(p,m)).fetchone(): reason='duplicate grain'
            else:
                sectors[p]=s
                db.execute('INSERT INTO silver VALUES (?,?,?,?,?,?)',(p,s,m,a,b,d))
        if reason: db.execute('INSERT INTO rejects VALUES (?,?)',(n,reason))
    db.executescript("""
    INSERT INTO dim_project SELECT DISTINCT project,sector FROM silver ORDER BY project;
    INSERT INTO dim_month SELECT DISTINCT month FROM silver ORDER BY month;
    INSERT INTO fact SELECT project,month,plan,actual,days_late FROM silver ORDER BY project,month;
    """)
    return db

def extract(db,query):
    cur=db.execute(query)
    return [[d[0] for d in cur.description], *[list(row) for row in cur]]

def workbook(db):
    w=Workbook()
    w.remove(w.active)
    for name,q in [('KPI','SELECT * FROM kpi ORDER BY sector,month'),('Facts','SELECT * FROM fact ORDER BY project,month'),('Rejects','SELECT * FROM rejects ORDER BY line')]:
        sh=w.create_sheet(name)
        for row in extract(db,q): sh.append(row)
        sh.freeze_panes='B2'
        if sh.max_row>1:
            tbl=Table(displayName=name+'Table',ref=sh.dimensions)
            tbl.tableStyleInfo=TableStyleInfo(name='TableStyleMedium2',showRowStripes=True)
            sh.add_table(tbl)
        for col in sh.columns:
            sh.column_dimensions[col[0].column_letter].width=max(13,min(28,len(str(col[0].value))+4))
    sh=w['KPI']
    for row in sh.iter_rows(min_row=2,min_col=4,max_col=6):
        for c in row: c.number_format='#,##0 "€"'
    if sh.max_row>1:
        sh.conditional_formatting.add(f'F2:F{sh.max_row}',ColorScaleRule(start_type='min',start_color='BEE6D4',end_type='max',end_color='FB9E8C'))
    sh=w.create_sheet('Portfolio',0)
    sh.append(['Secteur','Budget EUR','Réel EUR','Écart %','Snapshots en retard %'])
    for idx,(s,) in enumerate(db.execute('SELECT DISTINCT sector FROM dim_project ORDER BY sector'),2):
        sh.append([s,f'=SUMIF(KPI!A:A,A{idx},KPI!D:D)',f'=SUMIF(KPI!A:A,A{idx},KPI!E:E)',f'=IF(B{idx}=0,"",(C{idx}-B{idx})/B{idx})',f'=IFERROR(SUMIF(KPI!A:A,A{idx},KPI!G:G)/SUMIF(KPI!A:A,A{idx},KPI!C:C),"")'])
        sh[f'D{idx}'].number_format=sh[f'E{idx}'].number_format='0.0%'
    sh.freeze_panes='B2'
    for k in 'ABCDE': sh.column_dimensions[k].width=25
    if sh.max_row>1:
        ch=BarChart(); ch.title='Budget / dépenses par secteur'; ch.y_axis.title='EUR'
        ch.add_data(Reference(sh,min_col=2,max_col=3,min_row=1,max_row=sh.max_row),titles_from_data=True)
        ch.set_categories(Reference(sh,min_col=1,min_row=2,max_row=sh.max_row))
        sh.add_chart(ch,'A8')
    return w

def run(output, source=None):
    output.mkdir(parents=True,exist_ok=True)
    if source:
        with source.open(newline='',encoding='utf-8-sig') as f:
            reader=csv.reader(f)
            if next(reader,None)!=FIELDS: raise ValueError('En-têtes CSV incompatibles')
            rows=list(reader)
            if any(len(r)!=len(FIELDS) for r in rows): raise ValueError('Nombre de colonnes invalide')
    else:
        rows=fixture()
    db=build(rows)
    for name in ['bronze','rejects','silver','dim_project','dim_month','fact','kpi']:
        with (output/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:
            csv.writer(f).writerows(extract(db,'SELECT * FROM '+name+(' ORDER BY 1,2' if name != 'dim_month' else ' ORDER BY 1')))
    workbook(db).save(output/'pilotage.xlsx')
    return tuple(db.execute('SELECT (SELECT count(*) FROM bronze),(SELECT count(*) FROM fact),(SELECT count(*) FROM rejects)').fetchone())

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=Path('output'))
    p.add_argument('--input',type=Path)
    a=p.parse_args()
    total,valid,rejected=run(a.out,a.input)
    print(f'{total} entrées, {valid} snapshots valides, {rejected} rejets')
