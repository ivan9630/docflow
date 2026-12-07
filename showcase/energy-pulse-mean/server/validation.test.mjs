import test from 'node:test';import assert from 'node:assert/strict';import {filterSeverity,validId} from './validation.mjs';
test('valid filter',()=>assert.deepEqual(filterSeverity('critical'),{severity:'critical'}));
test('empty filter',()=>assert.deepEqual(filterSeverity(''),{}));
test('reject injected filter',()=>assert.throws(()=>filterSeverity({$ne:null})));
test('validate identifiers',()=>{assert.equal(validId('a'.repeat(24)),true);assert.equal(validId('x'),false);});
