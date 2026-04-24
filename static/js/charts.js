function drawRatingGraph(canvasId, labels, data, colorRGB) {
  const ctx = document.getElementById(canvasId).getContext('2d');
  new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: [{
        label: 'Rating',
        data: data,
        borderColor: `rgb(${colorRGB})`,
        backgroundColor: `rgba(${colorRGB}, 0.08)`,
        borderWidth: 2,
        pointRadius: 3,
        pointHoverRadius: 5,
        pointBackgroundColor: `rgb(${colorRGB})`,
        fill: true,
        tension: 0.3,
      }]
    },
    options: {
      responsive: true,
      interaction: { intersect: false, mode: 'index' },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: '#0f1724',
          borderColor: '#1e2d45',
          borderWidth: 1,
          titleColor: '#e2e8f0',
          bodyColor: '#64748b',
          padding: 10,
        }
      },
      scales: {
        x: {
          ticks: { color: '#64748b', font: { family: 'Space Mono', size: 10 }, maxTicksLimit: 8 },
          grid:  { color: '#1e2d45' },
        },
        y: {
          ticks: { color: '#64748b', font: { family: 'Space Mono', size: 10 } },
          grid:  { color: '#1e2d45' },
        }
      }
    }
  });
}


function drawDualRatingGraph(canvasId, r1, r2, handle1, handle2) {
  const ctx = document.getElementById(canvasId).getContext('2d');
  new Chart(ctx, {
    type: 'line',
    data: {
      labels: r1.map((_, i) => i + 1),
      datasets: [
        {
          label: handle1,
          data: r1.map(d => d.rating),
          borderColor: 'rgb(79,142,247)',
          backgroundColor: 'rgba(79,142,247,0.08)',
          borderWidth: 2,
          pointRadius: 2,
          fill: true,
          tension: 0.3,
        },
        {
          label: handle2,
          data: r2.map(d => d.rating),
          borderColor: 'rgb(34,211,238)',
          backgroundColor: 'rgba(34,211,238,0.08)',
          borderWidth: 2,
          pointRadius: 2,
          fill: true,
          tension: 0.3,
        }
      ]
    },
    options: {
      responsive: true,
      interaction: { intersect: false, mode: 'index' },
      plugins: {
        legend: {
          display: true,
          labels: { color: '#e2e8f0', font: { family: 'Space Mono', size: 11 } }
        },
        tooltip: {
          backgroundColor: '#0f1724',
          borderColor: '#1e2d45',
          borderWidth: 1,
          titleColor: '#e2e8f0',
          bodyColor: '#64748b',
          padding: 10,
        }
      },
      scales: {
        x: {
          ticks: { color: '#64748b', font: { family: 'Space Mono', size: 10 }, maxTicksLimit: 8 },
          grid:  { color: '#1e2d45' },
        },
        y: {
          ticks: { color: '#64748b', font: { family: 'Space Mono', size: 10 } },
          grid:  { color: '#1e2d45' },
        }
      }
    }
  });
}


function drawRadarChart(canvasId, tags, data1, data2, handle1, handle2) {
  const ctx = document.getElementById(canvasId).getContext('2d');
  new Chart(ctx, {
    type: 'radar',
    data: {
      labels: tags.map(t => t.charAt(0).toUpperCase() + t.slice(1)),
      datasets: [
        {
          label: handle1,
          data: data1,
          borderColor: 'rgb(79,142,247)',
          backgroundColor: 'rgba(79,142,247,0.15)',
          borderWidth: 2,
          pointBackgroundColor: 'rgb(79,142,247)',
          pointRadius: 3,
        },
        {
          label: handle2,
          data: data2,
          borderColor: 'rgb(34,211,238)',
          backgroundColor: 'rgba(34,211,238,0.15)',
          borderWidth: 2,
          pointBackgroundColor: 'rgb(34,211,238)',
          pointRadius: 3,
        }
      ]
    },
    options: {
      responsive: true,
      plugins: {
        legend: {
          display: true,
          labels: { color: '#e2e8f0', font: { family: 'Space Mono', size: 11 } }
        },
        tooltip: {
          backgroundColor: '#0f1724',
          borderColor: '#1e2d45',
          borderWidth: 1,
          titleColor: '#e2e8f0',
          bodyColor: '#64748b',
          padding: 10,
        }
      },
      scales: {
        r: {
          ticks:    { color: '#64748b', backdropColor: 'transparent', font: { size: 10 } },
          grid:     { color: '#1e2d45' },
          pointLabels: { color: '#e2e8f0', font: { family: 'Space Mono', size: 11 } },
          angleLines:  { color: '#1e2d45' },
        }
      }
    }
  });
}