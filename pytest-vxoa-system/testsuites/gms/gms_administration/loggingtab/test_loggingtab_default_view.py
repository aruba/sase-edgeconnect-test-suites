import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.loggingtab,
    pytest.mark.TestLoggingTabDefaultView,
    pytest.mark.sanity_test
]
class TestLoggingTabDefaultView(ReportDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of 'LoggingTab' is correct
    author:tzhao
    """
    def init(self):
        self.report = LoggingTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        self.tg = TemplateGroups()
    
    def test_LoggingTabDefaultView(self):
        self.reportDefaultViewTemp()
        
    def before(self):
        app = self.tree.getAppliances()[0]
        self.step.genStep("Selete a appliance(%s) in the tree." % app)
        self.tree.select(app)
        self.report.be.text(ui_name=self.report.el['text def_link_template']).click(3)
        self.__add_receiver()
        TabNav().switch(self.report.menu_nav[1])
        self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
        self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
        self.report.waitWaitingDialogInvisiable()
        self.tree.disselect(app)
        
    
    def after(self):
        self.step.genStep("Reset the logging setting to default")
        app = self.tree.getAppliances()[0]
        self.tree.select(app)
        self.report.be.text(ui_name=self.report.el['text def_link_template']).click(3)
        self.tg.switchTempGroup(group_name=self.tg.el['default_temp_group'])
        self.tg.applyTemp(temps=self.tg.el['link tn_logging'])
    
    def __add_receiver(self):
        """
        add a receiver to the appliance selected
        """
        loc_logging = self.tg.be.icon(attr=self.tg.be.el['gms_templates_logging']['icon logging']).xpath
        groupname = genRandomChar(str_type="alphabet", length=8)
        self.tg.addTempGroup(groupname=groupname)  
        self.tg.switchTemplate(self.tg.be.el['gms_templates']['link tn_logging'])
        self.tg.be.button(ui_name=self.tg.be.el['gms_templates_logging']['button add'], section=loc_logging).click(1)
        self.tg.tb.set(value={self.tg.be.el['gms_templates_logging']['table hdr_receiver']: genIpAddr()})
        
        self.step.genInfo("Apply the new settings to the appliance")
        self.tg.applyTemp(temps=self.tg.el['link tn_logging'])
        self.tg.delTempGroup(groupnames=groupname)
        

