// Envelopes only, millimeters. Origin at front left, z=0 inside floor.
// A and B include bracket/support/clearance. Slim grey volumes are connector service spaces.
// Choose true for a single layout or false for a comparison of four.
single_view=false;
layout=0; // 0 short 2U, 1 single 1U, 2 dual 1U, 3 single 2U, 4 dual 2U
show_cover=false;
module enclosure(k) {
if(k==0) { // Short 2U
color("slategray") translate([0,0,-1.5]) cube([420,244,1.5]);
if(show_cover) color([.5,.6,.7,.3]) translate([0,0,80]) cube([420,244,.5]);
color([0.757, 0.851, 0.933]) translate([192,6,0]) cube([167.64,130,37]); // A
color([1.0, 0.835, 0.608]) translate([192,141,0]) cube([120,100,38]); // PD1
color([0.514, 0.875, 0.796]) translate([349,217,0]) cube([60,25,60]); // F1
color([0.835, 0.871, 0.894]) translate([3,0,0]) cube([12,55,24]); // A1
color([0.835, 0.871, 0.894]) translate([16,0,0]) cube([12,55,24]); // A2
color([0.835, 0.871, 0.894]) translate([29,0,0]) cube([12,55,24]); // A3
color([0.835, 0.871, 0.894]) translate([42,0,0]) cube([12,55,24]); // A4
color([0.835, 0.871, 0.894]) translate([55,0,0]) cube([12,55,24]); // A5
color([0.835, 0.871, 0.894]) translate([68,0,0]) cube([12,55,24]); // A6
color([0.835, 0.871, 0.894]) translate([81,0,0]) cube([12,55,24]); // A7
color([0.835, 0.871, 0.894]) translate([94,0,0]) cube([12,55,24]); // A8
color([0.835, 0.871, 0.894]) translate([107,0,0]) cube([12,55,24]); // A9
}
if(k==1) { // Single 1U
color("slategray") translate([0,0,-1.5]) cube([420,396,1.5]);
if(show_cover) color([.5,.6,.7,.3]) translate([0,0,40.5]) cube([420,396,.5]);
color([0.757, 0.851, 0.933]) translate([0,180,0]) cube([130,167.64,37]); // A
color([1.0, 0.835, 0.608]) translate([160,128,0]) cube([100,120,38]); // PD1
color([0.514, 0.875, 0.796]) translate([3,372,0]) cube([40,22,40]); // F1
color([0.514, 0.875, 0.796]) translate([45,372,0]) cube([40,22,40]); // F2
color([0.514, 0.875, 0.796]) translate([87,372,0]) cube([40,22,40]); // F3
color([0.835, 0.871, 0.894]) translate([3,0,0]) cube([12,55,24]); // A1
color([0.835, 0.871, 0.894]) translate([16,0,0]) cube([12,55,24]); // A2
color([0.835, 0.871, 0.894]) translate([29,0,0]) cube([12,55,24]); // A3
color([0.835, 0.871, 0.894]) translate([42,0,0]) cube([12,55,24]); // A4
color([0.835, 0.871, 0.894]) translate([55,0,0]) cube([12,55,24]); // A5
color([0.835, 0.871, 0.894]) translate([68,0,0]) cube([12,55,24]); // A6
color([0.835, 0.871, 0.894]) translate([81,0,0]) cube([12,55,24]); // A7
color([0.835, 0.871, 0.894]) translate([94,0,0]) cube([12,55,24]); // A8
color([0.835, 0.871, 0.894]) translate([107,0,0]) cube([12,55,24]); // A9
}
if(k==2) { // Dual 1U
color("slategray") translate([0,0,-1.5]) cube([420,396,1.5]);
if(show_cover) color([.5,.6,.7,.3]) translate([0,0,40.5]) cube([420,396,.5]);
color([0.757, 0.851, 0.933]) translate([0,180,0]) cube([130,167.64,37]); // A
color([1.0, 0.835, 0.608]) translate([160,128,0]) cube([100,120,38]); // PD1
color([0.514, 0.875, 0.796]) translate([3,372,0]) cube([40,22,40]); // F1
color([0.514, 0.875, 0.796]) translate([45,372,0]) cube([40,22,40]); // F2
color([0.514, 0.875, 0.796]) translate([87,372,0]) cube([40,22,40]); // F3
color([0.757, 0.851, 0.933]) translate([290,180,0]) cube([130,167.64,37]); // B
color([1.0, 0.835, 0.608]) translate([160,254,0]) cube([100,120,38]); // PD2
color([0.514, 0.875, 0.796]) translate([293,372,0]) cube([40,22,40]); // F4
color([0.514, 0.875, 0.796]) translate([335,372,0]) cube([40,22,40]); // F5
color([0.514, 0.875, 0.796]) translate([377,372,0]) cube([40,22,40]); // F6
color([0.835, 0.871, 0.894]) translate([3,0,0]) cube([12,55,24]); // A1
color([0.835, 0.871, 0.894]) translate([16,0,0]) cube([12,55,24]); // A2
color([0.835, 0.871, 0.894]) translate([29,0,0]) cube([12,55,24]); // A3
color([0.835, 0.871, 0.894]) translate([42,0,0]) cube([12,55,24]); // A4
color([0.835, 0.871, 0.894]) translate([55,0,0]) cube([12,55,24]); // A5
color([0.835, 0.871, 0.894]) translate([68,0,0]) cube([12,55,24]); // A6
color([0.835, 0.871, 0.894]) translate([81,0,0]) cube([12,55,24]); // A7
color([0.835, 0.871, 0.894]) translate([94,0,0]) cube([12,55,24]); // A8
color([0.835, 0.871, 0.894]) translate([107,0,0]) cube([12,55,24]); // A9
color([0.835, 0.871, 0.894]) translate([293,0,0]) cube([12,55,24]); // B1
color([0.835, 0.871, 0.894]) translate([306,0,0]) cube([12,55,24]); // B2
color([0.835, 0.871, 0.894]) translate([319,0,0]) cube([12,55,24]); // B3
color([0.835, 0.871, 0.894]) translate([332,0,0]) cube([12,55,24]); // B4
color([0.835, 0.871, 0.894]) translate([345,0,0]) cube([12,55,24]); // B5
color([0.835, 0.871, 0.894]) translate([358,0,0]) cube([12,55,24]); // B6
color([0.835, 0.871, 0.894]) translate([371,0,0]) cube([12,55,24]); // B7
color([0.835, 0.871, 0.894]) translate([384,0,0]) cube([12,55,24]); // B8
color([0.835, 0.871, 0.894]) translate([397,0,0]) cube([12,55,24]); // B9
}
if(k==3) { // Single 2U
color("slategray") translate([0,0,-1.5]) cube([420,396,1.5]);
if(show_cover) color([.5,.6,.7,.3]) translate([0,0,80]) cube([420,396,.5]);
color([0.757, 0.851, 0.933]) translate([0,180,0]) cube([130,167.64,37]); // A
color([1.0, 0.835, 0.608]) translate([160,128,0]) cube([100,120,38]); // PD1
color([0.514, 0.875, 0.796]) translate([3,368,0]) cube([60,26,60]); // F1
color([0.514, 0.875, 0.796]) translate([65,368,0]) cube([60,26,60]); // F2
color([0.835, 0.871, 0.894]) translate([3,0,0]) cube([12,55,24]); // A1
color([0.835, 0.871, 0.894]) translate([16,0,0]) cube([12,55,24]); // A2
color([0.835, 0.871, 0.894]) translate([29,0,0]) cube([12,55,24]); // A3
color([0.835, 0.871, 0.894]) translate([42,0,0]) cube([12,55,24]); // A4
color([0.835, 0.871, 0.894]) translate([55,0,0]) cube([12,55,24]); // A5
color([0.835, 0.871, 0.894]) translate([68,0,0]) cube([12,55,24]); // A6
color([0.835, 0.871, 0.894]) translate([81,0,0]) cube([12,55,24]); // A7
color([0.835, 0.871, 0.894]) translate([94,0,0]) cube([12,55,24]); // A8
color([0.835, 0.871, 0.894]) translate([107,0,0]) cube([12,55,24]); // A9
}
if(k==4) { // Dual 2U
color("slategray") translate([0,0,-1.5]) cube([420,396,1.5]);
if(show_cover) color([.5,.6,.7,.3]) translate([0,0,80]) cube([420,396,.5]);
color([0.757, 0.851, 0.933]) translate([0,180,0]) cube([130,167.64,37]); // A
color([1.0, 0.835, 0.608]) translate([160,128,0]) cube([100,120,38]); // PD1
color([0.514, 0.875, 0.796]) translate([3,368,0]) cube([60,26,60]); // F1
color([0.514, 0.875, 0.796]) translate([65,368,0]) cube([60,26,60]); // F2
color([0.757, 0.851, 0.933]) translate([290,180,0]) cube([130,167.64,37]); // B
color([1.0, 0.835, 0.608]) translate([160,254,0]) cube([100,120,38]); // PD2
color([0.514, 0.875, 0.796]) translate([293,368,0]) cube([60,26,60]); // F3
color([0.514, 0.875, 0.796]) translate([355,368,0]) cube([60,26,60]); // F4
color([0.835, 0.871, 0.894]) translate([3,0,0]) cube([12,55,24]); // A1
color([0.835, 0.871, 0.894]) translate([16,0,0]) cube([12,55,24]); // A2
color([0.835, 0.871, 0.894]) translate([29,0,0]) cube([12,55,24]); // A3
color([0.835, 0.871, 0.894]) translate([42,0,0]) cube([12,55,24]); // A4
color([0.835, 0.871, 0.894]) translate([55,0,0]) cube([12,55,24]); // A5
color([0.835, 0.871, 0.894]) translate([68,0,0]) cube([12,55,24]); // A6
color([0.835, 0.871, 0.894]) translate([81,0,0]) cube([12,55,24]); // A7
color([0.835, 0.871, 0.894]) translate([94,0,0]) cube([12,55,24]); // A8
color([0.835, 0.871, 0.894]) translate([107,0,0]) cube([12,55,24]); // A9
color([0.835, 0.871, 0.894]) translate([293,0,0]) cube([12,55,24]); // B1
color([0.835, 0.871, 0.894]) translate([306,0,0]) cube([12,55,24]); // B2
color([0.835, 0.871, 0.894]) translate([319,0,0]) cube([12,55,24]); // B3
color([0.835, 0.871, 0.894]) translate([332,0,0]) cube([12,55,24]); // B4
color([0.835, 0.871, 0.894]) translate([345,0,0]) cube([12,55,24]); // B5
color([0.835, 0.871, 0.894]) translate([358,0,0]) cube([12,55,24]); // B6
color([0.835, 0.871, 0.894]) translate([371,0,0]) cube([12,55,24]); // B7
color([0.835, 0.871, 0.894]) translate([384,0,0]) cube([12,55,24]); // B8
color([0.835, 0.871, 0.894]) translate([397,0,0]) cube([12,55,24]); // B9
}
}
if(single_view) enclosure(layout);
else for (i=[1:4]) translate([((i-1)%2)*470,floor((i-1)/2)*460,0]) enclosure(i);
