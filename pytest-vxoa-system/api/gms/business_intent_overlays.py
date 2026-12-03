from .report import TabReport

class BusinessIntentOverlaysTab(TabReport):
    def __init__(self):
        super(BusinessIntentOverlaysTab, self).__init__()
        self.el = self.be.el['gms_business_intent_overlays']
        self.tl = self.be.el['gms_tree']
        self.tl = self.be.el['gms_templates']
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_business_intent_overlays']]
