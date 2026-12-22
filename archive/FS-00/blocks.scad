// Wingtip supports. Print both together, flat on the bed. Dimensions in mm.
height_mm = 15;
$fn = 48;
module rounded(w,l,r) {
  offset(r=r) square([w-2*r,l-2*r],center=true);
}
for (x=[-16,16]) translate([x,0,0]) linear_extrude(height=height_mm)
  difference() {
    rounded(24,48,4);
    rounded(19,43,2);
  }
