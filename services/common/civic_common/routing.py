"""The rule that maps a department name to the complaint categories it handles.

The Department service owns routing and applies this rule. It lives in the
shared library only so tests in other services can describe a department by
name and get the same categories.
"""

from civic_common.enums import ComplaintCategory

# Words in a department name -> complaint categories that department handles.
# A department name can match several rules (e.g. "Water Supply & Sewerage").
DEPARTMENT_CATEGORY_RULES = (
    (("ROAD", "PUBLIC WORKS", "PWD", "INFRASTRUCTURE"), (ComplaintCategory.ROAD,)),
    (("WATER",), (ComplaintCategory.WATER,)),
    (("ELEC", "LIGHT", "POWER"), (ComplaintCategory.ELECTRICITY, ComplaintCategory.STREET_LIGHT)),
    (("GARBAGE", "WASTE", "SANITATION"), (ComplaintCategory.GARBAGE, ComplaintCategory.SANITATION)),
    (("DRAIN", "SEWER", "SEWAGE"), (ComplaintCategory.DRAINAGE,)),
    (("PARK", "FOREST", "GARDEN"), (ComplaintCategory.PARKS,)),
    (("NOISE", "POLLUTION"), (ComplaintCategory.NOISE,)),
)


def categories_for_department_name(name):
    """Return the set of complaint categories a department name covers."""
    upper = (name or "").upper()
    categories = set()
    for keywords, cats in DEPARTMENT_CATEGORY_RULES:
        if any(keyword in upper for keyword in keywords):
            categories.update(str(c) for c in cats)
    return categories
