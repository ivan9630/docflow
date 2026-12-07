import express from 'express';
import {connect,Alert} from './model.mjs';
import {filterSeverity,validId} from './validation.mjs';
const app=express();app.use(express.json({limit:'16kb'}));
app.get('/api/alerts',async(req,res,next)=>{let filter;try{filter=filterSeverity(req.query.severity);}catch(e){return res.status(400).json({error:e.message});}try{res.json(await Alert.find(filter).sort({createdAt:-1}).limit(100).lean());}catch(e){next(e);}});
app.patch('/api/alerts/:id/ack',async(req,res,next)=>{if(!validId(req.params.id))return res.status(400).json({error:'Invalid id'});try{const item=await Alert.findOneAndUpdate({_id:req.params.id,status:'open'},{$set:{status:'acknowledged'},$push:{history:{at:new Date(),action:'acknowledged'}}},{new:true});if(!item)return res.status(409).json({error:'Missing or already acknowledged'});res.json(item);}catch(e){next(e);}});
app.use((err,req,res,next)=>{console.error(err.message);res.status(500).json({error:'Internal error'});});
await connect();app.listen(3000,'127.0.0.1',()=>console.log('EnergyPulse API ready'));
