// Initialize form handler
document.addEventListener('DOMContentLoaded', function() {
  const form = document.getElementById('churnForm');
  form.addEventListener('submit', function(e) {
    e.preventDefault();
    sendData();
  });
});

// Main prediction function
async function sendData() {
  // Get form data
  const data = {
    gender: document.getElementById('gender').value,
    SeniorCitizen: parseInt(document.getElementById('SeniorCitizen').value),
    Partner: document.getElementById('Partner').value,
    Dependents: document.getElementById('Dependents').value,
    tenure: parseInt(document.getElementById('tenure').value),
    PhoneService: document.getElementById('PhoneService').value,
    MultipleLines: document.getElementById('MultipleLines').value,
    InternetService: document.getElementById('InternetService').value,
    OnlineSecurity: document.getElementById('OnlineSecurity').value,
    OnlineBackup: document.getElementById('OnlineBackup').value,
    DeviceProtection: document.getElementById('DeviceProtection').value,
    TechSupport: document.getElementById('TechSupport').value,
    StreamingTV: document.getElementById('StreamingTV').value,
    StreamingMovies: document.getElementById('StreamingMovies').value,
    Contract: document.getElementById('Contract').value,
    PaperlessBilling: document.getElementById('PaperlessBilling').value,
    PaymentMethod: document.getElementById('PaymentMethod').value,
    MonthlyCharges: parseFloat(document.getElementById('MonthlyCharges').value),
    TotalCharges: parseFloat(document.getElementById('TotalCharges').value)
  };

  // Show loading state
  const predictBtn = document.getElementById('predictBtn');
  const btnText = predictBtn.querySelector('.btn-text');
  const btnLoader = predictBtn.querySelector('.btn-loader');
  const resultCard = document.getElementById('resultCard');
  
  predictBtn.disabled = true;
  btnText.style.display = 'none';
  btnLoader.style.display = 'inline';
  resultCard.style.display = 'none';

  try {
    // Use relative URL to work with Docker and local deployment
    const response = await fetch('/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const result = await response.json();
    displayResult(result.churn_prediction, data);
    
    // Scroll to result
    setTimeout(() => {
      resultCard.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }, 100);

  } catch (error) {
    console.error('Error:', error);
    displayError(error.message);
  } finally {
    // Reset button state
    predictBtn.disabled = false;
    btnText.style.display = 'inline';
    btnLoader.style.display = 'none';
  }
}

// Display prediction result
function displayResult(prediction, data) {
  const resultCard = document.getElementById('resultCard');
  const resultIcon = document.getElementById('resultIcon');
  const resultTitle = document.getElementById('resultTitle');
  const resultPrediction = document.getElementById('resultPrediction');
  const resultDetails = document.getElementById('resultDetails');

  const isChurn = prediction === 'Yes';

  // Set icon and title
  if (isChurn) {
    resultIcon.textContent = '⚠️';
    resultTitle.textContent = 'High Churn Risk Detected';
    resultPrediction.textContent = '🚨 Customer Likely to Churn';
    resultPrediction.className = 'result-prediction churn-yes';
  } else {
    resultIcon.textContent = '✅';
    resultTitle.textContent = 'Low Churn Risk';
    resultPrediction.textContent = '✨ Customer Likely to Stay';
    resultPrediction.className = 'result-prediction churn-no';
  }

  // Generate details
  const riskFactors = analyzeRiskFactors(data);
  const detailsHTML = generateDetailsHTML(isChurn, riskFactors, data);
  resultDetails.innerHTML = detailsHTML;

  // Show result card
  resultCard.style.display = 'block';
}

// Analyze risk factors
function analyzeRiskFactors(data) {
  const factors = [];

  // High risk factors
  if (data.tenure < 12) {
    factors.push({ type: 'risk', text: 'New customer (tenure < 12 months)' });
  }
  if (data.Contract === 'Month-to-month') {
    factors.push({ type: 'risk', text: 'Month-to-month contract' });
  }
  if (data.PaymentMethod === 'Electronic check') {
    factors.push({ type: 'risk', text: 'Electronic check payment' });
  }
  if (data.InternetService === 'Fiber optic') {
    factors.push({ type: 'risk', text: 'Fiber optic internet service' });
  }
  if (data.OnlineSecurity === 'No' && data.InternetService !== 'No') {
    factors.push({ type: 'risk', text: 'No online security' });
  }
  if (data.TechSupport === 'No' && data.InternetService !== 'No') {
    factors.push({ type: 'risk', text: 'No tech support' });
  }

  // Protective factors
  if (data.tenure >= 24) {
    factors.push({ type: 'protect', text: 'Long-term customer (2+ years)' });
  }
  if (data.Contract === 'Two year') {
    factors.push({ type: 'protect', text: 'Two-year contract' });
  }
  if (data.Partner === 'Yes') {
    factors.push({ type: 'protect', text: 'Has partner' });
  }
  if (data.Dependents === 'Yes') {
    factors.push({ type: 'protect', text: 'Has dependents' });
  }

  return factors;
}

// Generate details HTML
function generateDetailsHTML(isChurn, factors, data) {
  let html = '<div style="text-align: left; max-width: 600px; margin: 0 auto;">';
  
  if (isChurn) {
    html += '<p style="margin-bottom: 1rem; font-weight: 600; color: #92400e;">⚠️ Recommended Actions:</p>';
    html += '<ul style="list-style: none; padding: 0; margin-bottom: 1.5rem;">';
    html += '<li style="padding: 0.5rem 0; border-bottom: 1px solid #e2e8f0;">📞 Priority: Contact customer within 24 hours</li>';
    html += '<li style="padding: 0.5rem 0; border-bottom: 1px solid #e2e8f0;">💰 Offer: Retention discount or upgrade incentive</li>';
    html += '<li style="padding: 0.5rem 0; border-bottom: 1px solid #e2e8f0;">📋 Convert: Month-to-month to annual contract</li>';
    html += '<li style="padding: 0.5rem 0;">🎯 Follow-up: Schedule satisfaction survey</li>';
    html += '</ul>';
  } else {
    html += '<p style="margin-bottom: 1rem; font-weight: 600; color: #065f46;">✅ Customer Profile Strengths:</p>';
  }

  // Show key factors
  const riskFactors = factors.filter(f => f.type === 'risk');
  const protectFactors = factors.filter(f => f.type === 'protect');

  if (riskFactors.length > 0) {
    html += '<p style="margin-top: 1rem; margin-bottom: 0.5rem; font-weight: 600; color: #92400e;">Risk Factors:</p>';
    html += '<ul style="list-style: none; padding: 0; margin-bottom: 1rem;">';
    riskFactors.forEach(f => {
      html += `<li style="padding: 0.25rem 0; color: #64748b;">⚠ ${f.text}</li>`;
    });
    html += '</ul>';
  }

  if (protectFactors.length > 0) {
    html += '<p style="margin-top: 1rem; margin-bottom: 0.5rem; font-weight: 600; color: #065f46;">Protective Factors:</p>';
    html += '<ul style="list-style: none; padding: 0; margin-bottom: 1rem;">';
    protectFactors.forEach(f => {
      html += `<li style="padding: 0.25rem 0; color: #64748b;">✓ ${f.text}</li>`;
    });
    html += '</ul>';
  }

  // Customer summary
  html += '<div style="margin-top: 1.5rem; padding: 1rem; background: #f8fafc; border-radius: 0.5rem;">';
  html += '<p style="margin-bottom: 0.5rem; font-weight: 600;">📊 Customer Summary:</p>';
  html += `<p style="margin: 0.25rem 0; font-size: 0.875rem;">Tenure: ${data.tenure} months</p>`;
  html += `<p style="margin: 0.25rem 0; font-size: 0.875rem;">Contract: ${data.Contract}</p>`;
  html += `<p style="margin: 0.25rem 0; font-size: 0.875rem;">Monthly: $${data.MonthlyCharges.toFixed(2)}</p>`;
  html += `<p style="margin: 0.25rem 0; font-size: 0.875rem;">Total: $${data.TotalCharges.toFixed(2)}</p>`;
  html += '</div>';

  html += '</div>';
  return html;
}

// Display error message
function displayError(message) {
  const resultCard = document.getElementById('resultCard');
  const resultIcon = document.getElementById('resultIcon');
  const resultTitle = document.getElementById('resultTitle');
  const resultPrediction = document.getElementById('resultPrediction');
  const resultDetails = document.getElementById('resultDetails');

  resultIcon.textContent = '❌';
  resultTitle.textContent = 'Error';
  resultPrediction.textContent = '⚠️ Prediction Failed';
  resultPrediction.className = 'result-prediction';
  resultPrediction.style.background = 'linear-gradient(135deg, #fee2e2 0%, #fecaca 100%)';
  resultPrediction.style.color = '#991b1b';
  
  resultDetails.innerHTML = `
    <p style="color: #64748b; margin-top: 1rem;">
      Unable to connect to the prediction service. Please check:<br>
      • API server is running at http://localhost:8000<br>
      • Network connection is stable<br>
      • All form fields are filled correctly<br><br>
      <strong>Error:</strong> ${message}
    </p>
  `;

  resultCard.style.display = 'block';
}

// Reset form function
function resetForm() {
  document.getElementById('churnForm').reset();
  document.getElementById('resultCard').style.display = 'none';
  window.scrollTo({ top: 0, behavior: 'smooth' });
}