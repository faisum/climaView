let chart;

async function getWeather(){
  let city = document.getElementById("city").value.trim();
  
  if (!city) {
    alert("Please enter a city name");
    return;
  }

  try {
    let res = await fetch(`http://127.0.0.1:8001/api/live_weather?city=${city}`);
    let data = await res.json();
    
    console.log("Response:", data);

    if(data.error){
      alert("Error: " + data.error);
      return;
    }

    // Update city name and time
    document.getElementById("cityName").textContent = data.city;
    document.getElementById("weatherTime").textContent = new Date().toLocaleString();

    // Update main weather display
    document.getElementById("mainTemp").textContent = Math.round(data.live_temperature) + "°C";
    document.getElementById("weatherCondition").textContent = data.weather_condition;
    document.getElementById("feelsLike").textContent = Math.round(data.temp_feeling) + "°C";

    // Update detail cards
    document.getElementById("humidity").textContent = data.humidity + "%";
    document.getElementById("windSpeed").textContent = Math.round(data.wind_speed * 10) / 10 + " m/s";
    document.getElementById("windCategory").textContent = "(" + data.wind_category + ")";
    document.getElementById("rainPred").textContent = data.rain_prediction;
    document.getElementById("aiTemp").textContent = Math.round(data.AI_predicted_temperature) + "°C";

    // -------- CHART --------
    let temp = data.live_temperature;
    let temps = [temp, temp+1, temp-1, temp+2, temp];
    let labels = ["Now", "+1hr", "+2hr", "+3hr", "+4hr"];

    if(chart){
      chart.destroy();
    }

    const ctx = document.getElementById("tempChart").getContext('2d');
    chart = new Chart(ctx, {
      type: "line",
      data: {
        labels: labels,
        datasets: [{
          label: "Temperature (°C)",
          data: temps,
          borderColor: "#38bdf8",
          backgroundColor: "rgba(56, 189, 248, 0.1)",
          borderWidth: 3,
          fill: true,
          tension: 0.4,
          pointRadius: 6,
          pointBackgroundColor: "#38bdf8",
          pointBorderColor: "#ffffff",
          pointBorderWidth: 2,
          pointHoverRadius: 8
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            labels: {
              color: "#cbd5e1",
              font: { size: 14, weight: "600" }
            }
          }
        },
        scales: {
          x: {
            ticks: { color: "#cbd5e1" },
            grid: { color: "rgba(56, 189, 248, 0.1)" }
          },
          y: {
            ticks: { color: "#cbd5e1" },
            grid: { color: "rgba(56, 189, 248, 0.1)" }
          }
        }
      }
    });

    // -------- MAP --------
    document.getElementById("map").src = 
      `https://maps.google.com/maps?q=${data.city}&output=embed`;

  } catch(error) {
    console.error("Error fetching weather:", error);
    alert("Failed to fetch weather data. Check console for details.");
  }

}