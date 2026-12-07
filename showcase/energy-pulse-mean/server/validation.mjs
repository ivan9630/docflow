export function filterSeverity(value){if(value===undefined||value==='')return {};if(!['normal','warning','critical'].includes(value))throw new Error('Invalid severity');return {severity:value};}
export function validId(id){return typeof id==='string'&&/^[a-f0-9]{24}$/i.test(id);}
