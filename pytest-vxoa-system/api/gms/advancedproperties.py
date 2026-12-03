from .report import TabReport

class AdvProperties(TabReport):
    """
    Class for advanced properties.
    """
    def __init__(self):
        super(AdvProperties, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_adv_properties']]
        self.el = self.be.el['gms_orch_adv_properties']
        self.tb = self.tb(table=self.el['text title'])
        
