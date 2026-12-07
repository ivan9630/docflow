import mongoose from 'mongoose';
export const connect=()=>mongoose.connect(process.env.MONGO_URI||'mongodb://127.0.0.1:27017/energy_pulse');
const schema=new mongoose.Schema({site:{type:String,required:true},power:{type:Number,required:true,min:0},severity:{type:String,enum:['normal','warning','critical'],required:true},status:{type:String,enum:['open','acknowledged'],default:'open'},history:[{at:Date,action:String}]},{timestamps:true});
export const Alert=mongoose.model('Alert',schema);
