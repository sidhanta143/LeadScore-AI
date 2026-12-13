const numeric = [
  ['Do Not Email','Do Not Email','flag'],['Do Not Call','Do Not Call','flag'],
  ['TotalVisits','TotalVisits','number'],['Total Time Spent on Website','Total Time Spent on Website','number'],['Page Views Per Visit','Page Views Per Visit','number']
];
const categorical = [
  ['Last Activity','Last Activity'],['Country','Country'],['Specialization','Specialization'],
  ['What is your current occupation','What is your current occupation'],['Last Notable Activity','Last Notable Activity']
];
const dummies = {
  'Lead Origin': ['Lead Origin_Landing Page Submission','Lead Origin_Lead Add Form','Lead Origin_Lead Import','Lead Origin_Quick Add Form'],
  'Lead Source': ['Lead Source_Direct Traffic','Lead Source_Facebook','Lead Source_Google','Lead Source_Live Chat','Lead Source_NC_EDM','Lead Source_Olark Chat','Lead Source_Organic Search','Lead Source_Pay per Click Ads','Lead Source_Press_Release','Lead Source_Reference','Lead Source_Referral Sites','Lead Source_Social Media','Lead Source_WeLearn','Lead Source_Welingak Website','Lead Source_bing','Lead Source_blog','Lead Source_google','Lead Source_testone','Lead Source_welearnblog_Home','Lead Source_youtubechannel']
};
const $ = id => document.getElementById(id);
function nice(s){return s.replaceAll('_',' ').replace(/^Lead (Origin|Source) /,'').replace(/\b\w/g,c=>c.toUpperCase());}
function makeInput(name, type='number', hint=''){
  const wrap=document.createElement('div');wrap.className='field';
  const label=document.createElement('label');label.textContent=nice(name);label.htmlFor='f-'+name;
  const input=document.createElement('input');input.id='f-'+name;input.name=name;input.type='number';input.step=type==='flag'?'1':'any';input.min='0';input.value='0';
  if(type==='flag'){input.max='1';input.placeholder='0 = No, 1 = Yes';} else {input.placeholder='Enter numeric value';}
  wrap.append(label,input);if(hint){const h=document.createElement('div');h.className='hint';h.textContent=hint;wrap.append(h);}return wrap;
}
numeric.forEach(([label,key,type])=>$('numeric-fields').append(makeInput(key,type)));
categorical.forEach(([label,key])=>$('category-fields').append(makeInput(key,'category','Encoded integer from the original training encoder')));
Object.entries(dummies).forEach(([group,keys])=>{
 const box=document.createElement('div');box.className='check-group';const h=document.createElement('h4');h.textContent=group;box.append(h);const checks=document.createElement('div');checks.className='checks';
 keys.forEach(key=>{const label=document.createElement('label');label.className='check-option';const input=document.createElement('input');input.type='checkbox';input.name=key;input.value='1';label.append(input,document.createTextNode(nice(key)));checks.append(label);});box.append(checks);$('dummy-fields').append(box);
});
function getFeatures(){const features={};[...numeric.map(x=>x[1]),...categorical.map(x=>x[1])].forEach(k=>{const el=document.querySelector(`[name="${CSS.escape(k)}"]`);features[k]=Number(el.value||0)});Object.values(dummies).flat().forEach(k=>{features[k]=document.querySelector(`[name="${CSS.escape(k)}"]`).checked?1:0});return features;}
function toast(msg){const t=$('toast');t.textContent=msg;t.classList.add('show');setTimeout(()=>t.classList.remove('show'),3200)}
async function checkHealth(){try{const r=await fetch('/api/health');if(!r.ok)throw Error();const d=await r.json();$('api-status').textContent=`Connected · ${d.feature_count} features`;}catch{$('api-status').textContent='API connection unavailable';}}
checkHealth();
$('prediction-form').addEventListener('submit',async e=>{e.preventDefault();const btn=$('predict-btn');btn.disabled=true;btn.innerHTML='<span>◌</span> Predicting…';try{const response=await fetch('/api/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({features:getFeatures()})});const data=await response.json();if(!response.ok)throw Error(typeof data.detail==='string'?data.detail:JSON.stringify(data.detail));const p=data.conversion_probability;$('empty-state').classList.add('hidden');$('result-content').classList.remove('hidden');$('result-label').textContent=data.label;$('result-label').classList.toggle('negative',data.prediction===0);$('score-number').textContent=p.toFixed(2);$('progress-fill').style.width=p+'%';$('converted-pct').textContent=p.toFixed(2)+'%';$('not-converted-pct').textContent=(100-p).toFixed(2)+'%';$('result-verdict').textContent=data.prediction===1?'The model predicts this lead belongs to the converted class.':'The model predicts this lead belongs to the not-converted class.';toast('Prediction completed using your Random Forest model.');}catch(err){toast('Prediction error: '+err.message);}finally{btn.disabled=false;btn.innerHTML='<span>✦</span> Predict conversion <span class="arrow">→</span>';}});
$('reset-btn').addEventListener('click',()=>{setTimeout(()=>{$('result-content').classList.add('hidden');$('empty-state').classList.remove('hidden');$('progress-fill').style.width='0%';},0)});
