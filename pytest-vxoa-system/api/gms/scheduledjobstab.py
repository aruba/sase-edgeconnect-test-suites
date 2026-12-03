from .report import TabReport
from api.common.appliancerestsession import RestURL

class ScheduledJobsTab(TabReport):
    """
    Operations on 'Scheduled Jobs' tab in GMS.
    """
    def __init__(self, default_view=True):
        super(ScheduledJobsTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],self.be.el['gms_main_menu']['link tabs_scheduled_jobs']]
        self.default_view = default_view
        if default_view:
            self.el = self.be.el['gms_scheduled_jobs']
            self.tb(index=self.el['table description'])
        else:
            self.el = self.be.el['gms_historical_jobs']
            self.tb(index=self.el['table hdr_j_des'])
    
    def delJobs(self, contain_string=''):
        """
        Delete jobs which contain the specific string.
        contain_string: string
        """
        self.be.inputbox(ui_name=self.el['inputbox search']).set(contain_string)
        for i in range(len(self.tb.data())):
            self.be.icon(attr=self.be.el['common_element']['icon delete_icon'], section=self.be.icon(attr=self.be.el['common_element']['icon grid_canvas']).xpath).click(1)
            self.be.button(ui_name=self.el['button delete']).click(1)
