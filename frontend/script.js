let chart;
let compareChart;
let forecastChart;

async function getWeather(){

let city=document.getElementById("city").value;

let res=await fetch(`http://127.0.0.1:8000/live_weather?city=${city}`);

let data=await res.json();

document.getElementById("result").innerHTML=

`
Live Temperature : ${data.live_temperature} °C <br>
Humidity : ${data.humidity}% <br>
Wind Speed : ${data.wind_speed} m/s <br>
AI Predicted Temperature : ${data.AI_predicted_temperature} °C
`;

document.getElementById("weatherIcon").src=
"https://openweathermap.org/img/wn/01d@2x.png";


let temp=data.live_temperature;
let aiTemp=data.AI_predicted_temperature;


/* Temperature Trend Chart */

let temps=[temp,temp+1,temp-1,temp+2,temp];
let labels=["Now","+1hr","+2hr","+3hr","+4hr"];

if(chart){
chart.destroy();
}

chart=new Chart(document.getElementById("tempChart"),{
type:"line",
data:{
labels:labels,
datasets:[{
label:"Temperature Forecast (°C)",
data:temps,
borderWidth:3
}]
}
});


/* AI vs Live Chart */

if(compareChart){
compareChart.destroy();
}

compareChart=new Chart(document.getElementById("compareChart"),{
type:"bar",
data:{
labels:["Live Temperature","AI Prediction"],
datasets:[{
label:"Temperature Comparison",
data:[temp,aiTemp],
borderWidth:2
}]
}
});


/* 5 Day Forecast Chart (Sample data) */

let forecastTemps=[temp+1,temp+2,temp,temp+3,temp+1];

let days=["Day 1","Day 2","Day 3","Day 4","Day 5"];

if(forecastChart){
forecastChart.destroy();
}

forecastChart=new Chart(document.getElementById("forecastChart"),{
type:"line",
data:{
labels:days,
datasets:[{
label:"5 Day Forecast (°C)",
data:forecastTemps,
borderWidth:3
}]
}
});

}