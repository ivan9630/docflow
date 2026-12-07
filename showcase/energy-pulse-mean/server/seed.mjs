import {connect,Alert} from './model.mjs';import mongoose from 'mongoose';
await connect();
for(let i=1;i<=12;i++){const site='Microgrid '+String(i).padStart(2,'0');await Alert.updateOne({site},{$setOnInsert:{site,power:25+i*13,severity:i%4===0?'critical':i%3===0?'warning':'normal',status:'open',history:[]}},{upsert:true});}
await mongoose.disconnect();
