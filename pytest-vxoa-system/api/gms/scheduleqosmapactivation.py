from .report import TabReport

class ScheduleQA(TabReport):
    """
    Load Schedule QosMap Activation dialog from UI
    """
    def __init__(self):
        super(ScheduleQA, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link mtn_scheduled_qosmap']]
        self.el = self.be.el['gms_schedule_qosmap_activation']
    
    @property
    def tb1(self):
        return self.tb(table=self.be.icon(attr=self.el['icon app_grid']).xpath)
    
    @property
    def tb2(self):
        return self.tb(table=self.be.icon(attr=self.el['icon qa_grid']).xpath)
        
