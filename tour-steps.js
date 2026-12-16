// The tour of "Phnom Penh Evictions": one step per control, in the order a reader
// meets them. Engine: tour.js, the same file in every GIS for Equity app. Steps
// set their own scene through window.APP, so Back and Next work in any order.
(function(){
'use strict';

var STEPS = [
  {at:'#map', say:'Phnom Penh. Orange circles are settlements whose families were evicted, sized by families. Yellow stars are relocation sites; blue lines show who was moved where. Purple dots are communities under threat of eviction. This is 2006.',
    act:function(){ APP.year(2006); }},
  {at:'#map', say:'This year\'s evictions and moves are bright and named; earlier years fade back, so the new ones stand out.'},
  {at:'#play', say:'Play runs year by year, 1990 to 2014. Quiet years go by twice as fast.'},
  {at:'#speed', say:'Change the speed: 1, 2, 4 or half speed.'},
  {at:'#slider', say:'Drag to any year.'},
  {at:'#chart', say:'Families evicted each year (above; the blue part went to a known relocation site) and families newly under threat (below). Click a year to go there.'},
  {at:'#details', say:'Point at any circle or star for its families, years, destinations and sources; its moves come forward. Click to keep it here. Here, Sambok Chap, the largest eviction in the record.',
    act:function(){ APP.site('V36'); }},
  {at:'#list', say:'This year\'s evictions, one by one.'},
  {at:'#title .k', say:'The legend is also the layer list: switch layers off, or tap a category to hide it.'},
  {at:'.leaflet-control-layers', say:'Change the base map: light gray, streets or satellite.'},
  {at:'.me-btn', say:'Show where you are on the map.'},
  {at:'#aboutBtn', say:'Where the records come from, and what is missing from the map.',
    act:function(){ APP.reset(); }}
];

function start(){ Tour.start(STEPS, {seen:'evictions-tour-seen', done:function(){ APP.reset(); }}); }
document.getElementById('tourBtn').addEventListener('click', start);
})();
