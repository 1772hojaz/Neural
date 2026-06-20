// Minimal assessment JS placeholder
console.log('assessment.js loaded');

// Example: collect simple form values to compute reaction_time_avg client-side
function computeReactionAvg() {
  const t1 = parseFloat(document.querySelector('[name="reaction_time_trial_1"]').value) || 0;
  const t2 = parseFloat(document.querySelector('[name="reaction_time_trial_2"]').value) || 0;
  const t3 = parseFloat(document.querySelector('[name="reaction_time_trial_3"]').value) || 0;
  const values = [t1, t2, t3].filter(v => v>0);
  if(values.length) {
    const avg = values.reduce((a,b)=>a+b,0)/values.length;
    const el = document.createElement('input');
    el.type='hidden'; el.name='reaction_time_avg'; el.value=avg;
    document.getElementById('assessment-form').appendChild(el);
  }
}

document.addEventListener('submit', function(e){
  computeReactionAvg();
});
