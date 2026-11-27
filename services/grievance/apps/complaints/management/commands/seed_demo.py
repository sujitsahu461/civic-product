"""Create demonstration complaints (the same ones the monolith's seed script made).

    python manage.py seed_demo        (run Identity's seed_demo first; Identity must be running)
"""

import random
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.complaints.models import Complaint, ComplaintCategory, ComplaintPriority, ComplaintStatus
from apps.userrefs.models import UserRef
from civic_common.enums import UserRole

# title, description, category, priority, status, address, resolution notes, filed days ago, resolved days ago
COMPLAINTS = [
    # Road & Infrastructure
    ("Deep potholes after monsoon rain near VSS Stadium", "Heavy water logging and 2ft deep potholes causing severe vehicle damage and traffic bottleneck.", ComplaintCategory.ROAD, ComplaintPriority.HIGH, ComplaintStatus.RESOLVED, "Main Gate, VSS Stadium, Sambalpur", "Road repairs executed with bitumen hot mix. Inspected and approved.", 22, 18),
    ("Broken culvert bridge railing on Ring Road", "Damaged guard railing exposes commuters to canal edge hazard.", ComplaintCategory.ROAD, ComplaintPriority.URGENT, ComplaintStatus.IN_PROGRESS, "Ring Road, Ward 12, Cuttack", "Temporary barricading installed. Pre-cast RCC repair work order issued.", 14, None),
    ("Sunken road manhole cover causing accidents", "Manhole cover is 6 inches below asphalt grade on arterial road.", ComplaintCategory.ROAD, ComplaintPriority.HIGH, ComplaintStatus.ASSIGNED, "Uditnagar Main Road, Rourkela", "", 8, None),
    ("Crumbling pedestrian sidewalk on MG Avenue", "Paver blocks displaced by tree roots, causing tripping hazard for elderly citizens.", ComplaintCategory.ROAD, ComplaintPriority.MEDIUM, ComplaintStatus.PENDING, "MG Avenue, Ward 4, Bhubaneswar", "", 3, None),
    ("Damaged speed breaker near DAV Public School", "Unmarked irregular speed bump causing two-wheeler skidding.", ComplaintCategory.ROAD, ComplaintPriority.HIGH, ComplaintStatus.RESOLVED, "School Road, Sambalpur", "Repainted with reflective thermoplastic markings and leveled.", 28, 25),

    # Water Supply
    ("Underground water distribution pipeline leakage", "Continuous high-pressure drinking water leakage flooding street since 24 hours.", ComplaintCategory.WATER, ComplaintPriority.URGENT, ComplaintStatus.RESOLVED, "Sector 4 Market Complex, Rourkela", "Defective 100mm PVC joint replaced and pressure restored.", 19, 17),
    ("Low water pressure during morning municipal supply", "Residents from 2nd floor and above receiving zero municipal tap flow.", ComplaintCategory.WATER, ComplaintPriority.MEDIUM, ComplaintStatus.IN_PROGRESS, "Badambadi Colony, Cuttack", "Booster pump maintenance underway at Sector pump house.", 11, None),
    ("Turbid brownish water supply in Ward 7", "Tap water contains suspended sediments and odor.", ComplaintCategory.WATER, ComplaintPriority.HIGH, ComplaintStatus.RESOLVED, "Khetrajpur Area, Sambalpur", "Sedimentation tank desilted, chlorination dosage recalibrated. Sample cleared laboratory test.", 25, 23),
    ("Broken public water standpost tap wasting drinking water", "Brass tap valve sheared off at community point.", ComplaintCategory.WATER, ComplaintPriority.LOW, ComplaintStatus.PENDING, "Bargarh Bus Stand Road, Bargarh", "", 2, None),

    # Garbage & Waste
    ("Overflowing community garbage dump near primary health centre", "Solid municipal waste scattered outside bins, generating foul odor and stray animals.", ComplaintCategory.GARBAGE, ComplaintPriority.URGENT, ComplaintStatus.RESOLVED, "Near PHC, Civil Township, Rourkela", "Special clearance tractor dispatched. Disinfected with bleaching powder. Twin 1100L HDPE bins placed.", 16, 15),
    ("Irregular door-to-door waste collection vehicle", "Compactor truck has missed scheduled collection for 4 consecutive days.", ComplaintCategory.GARBAGE, ComplaintPriority.MEDIUM, ComplaintStatus.IN_PROGRESS, "Sailashree Vihar, Bhubaneswar", "Route driver reassigned; backlog pickup executed.", 9, None),
    ("Illegal commercial plastic dumping along canal bank", "Commercial packaging waste dumped unlawfully overnight.", ComplaintCategory.GARBAGE, ComplaintPriority.HIGH, ComplaintStatus.ASSIGNED, "Taldanda Canal Road, Cuttack", "", 5, None),
    ("Construction debris blocking rainwater gutter", "Building rubble dumped onto open stormwater drain by private contractor.", ComplaintCategory.GARBAGE, ComplaintPriority.HIGH, ComplaintStatus.RESOLVED, "Budharaja Hill Road, Sambalpur", "Debris cleared with JCB. Municipal fine notice served on property owner.", 29, 27),

    # Electricity & Street Lights
    ("Non-functioning LED street lights across entire lane", "12 consecutive street poles dark for past week, raising security concern.", ComplaintCategory.ELECTRICITY, ComplaintPriority.HIGH, ComplaintStatus.RESOLVED, "Lane 3, Chhend Colony, Rourkela", "Phase wire junction box repaired and 8 LED luminaires replaced.", 21, 20),
    ("Low-hanging electrical cable over public road", "Loose HT overhead wire hanging dangerously close to truck traffic.", ComplaintCategory.ELECTRICITY, ComplaintPriority.URGENT, ComplaintStatus.RESOLVED, "Modipara Chowk, Sambalpur", "Emergency lineman team restaged and tensioned the overhead line.", 12, 11),
    ("Flickering high-mast lighting tower at main roundabout", "Intermittent power surge causing high mast to trip repeatedly.", ComplaintCategory.ELECTRICITY, ComplaintPriority.MEDIUM, ComplaintStatus.IN_PROGRESS, "Madhupatna Square, Cuttack", "Timer relay and control panel ballast undergoing replacement.", 7, None),
    ("Exposed electrical wiring at base of utility pole", "Open service wire near footpath without protective conduit.", ComplaintCategory.ELECTRICITY, ComplaintPriority.HIGH, ComplaintStatus.ASSIGNED, "Janpath, Ward 15, Bhubaneswar", "", 4, None),

    # Drainage & Sewage
    ("Clogged stormwater drain leading to street inundation", "Monsoon drain choked with silt and polythene; 10 houses experiencing backflow.", ComplaintCategory.DRAINAGE, ComplaintPriority.URGENT, ComplaintStatus.RESOLVED, "Dhanupali Ward 6, Sambalpur", "Suction jetting machine cleared 40 meters of blocked concrete pipe.", 24, 22),
    ("Damaged concrete slab on open municipal drain", "Broken top cover exposes deep stormwater sewer on school walking route.", ComplaintCategory.DRAINAGE, ComplaintPriority.HIGH, ComplaintStatus.IN_PROGRESS, "Koel Nagar, Rourkela", "Heavy duty RCC slab cast; curing completed, installation scheduled.", 10, None),
    ("Sewage line overflow into residential colony road", "Manhole overflowing with foul sewage liquid during peak morning hours.", ComplaintCategory.DRAINAGE, ComplaintPriority.URGENT, ComplaintStatus.RESOLVED, "Buxi Bazaar, Cuttack", "Super suction machine deployed. Blockage dislodged.", 17, 16),
    ("Stagnant water ponding due to improper drain slope", "Rainwater remains trapped in roadside hollow for over 72 hours.", ComplaintCategory.DRAINAGE, ComplaintPriority.LOW, ComplaintStatus.PENDING, "Patia Ward 10, Bhubaneswar", "", 1, None),
]


class Command(BaseCommand):
    help = "Create demonstration complaints (skips titles that already exist)."

    def handle(self, *args, **options):
        citizens = UserRef.objects.with_roles([UserRole.CITIZEN])
        officers = UserRef.objects.with_roles([UserRole.AUTHORITY])
        if not citizens or not officers:
            self.stderr.write("No demo users in Identity. Run its seed_demo first.")
            return

        now = timezone.now()
        created = 0
        for title, desc, cat, prio, stat, loc, notes, days_ago, res_days_ago in COMPLAINTS:
            if Complaint.objects.filter(title=title).exists():
                continue
            complaint = Complaint.objects.create(
                citizen=random.choice(citizens),
                assigned_authority=random.choice(officers) if stat != ComplaintStatus.PENDING else None,
                category=cat,
                priority=prio,
                status=stat,
                title=title,
                description=desc,
                location_address=loc,
                latitude=round(21.4669 + (random.random() - 0.5) * 0.5, 6),
                longitude=round(83.9812 + (random.random() - 0.5) * 0.5, 6),
                resolution_notes=notes,
                resolved_at=(now - timedelta(days=res_days_ago)) if res_days_ago is not None else None,
            )
            Complaint.objects.filter(pk=complaint.pk).update(created_at=now - timedelta(days=days_ago))
            created += 1
        self.stdout.write(f"Demo complaints: {created} created. Total: {Complaint.objects.count()}.")
