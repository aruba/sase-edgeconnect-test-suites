import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_manage_appliance_verify_cancel
]
class TestTunnelGroupstabManageApplianceVerifyCancel(unittest.TestCase):
    """
    Verify cancel button work fine in Tunnel Groups -->manage appliance and tunnel group page 
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = TunnelgroupsTab()
        self.page = TunnelgroupsTab(False)
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole_page'],ignore_hidden = True).xpath
        self.name = genRandomChar('alphabet', 8)
        self.app = ApMgmGlobals.getAppliance()

    def test_TunnelGroupstab_Manage_Appliance_VerifyCancel(self):
        self.step.genStep("input a valid tunnal group name and add it")
        self.report.be.link(ui_name=self.report.el['link def_add_name'],section=self.el_section).click(1)
        self.report.be.inputbox(ui_name=self.report.el['inputbox tunnel_name'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).set(self.name)
        self.report.be.button(ui_name=self.report.el['button add'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text suc_add_data']).is_displayed())
        
        self.step.genStep("turn to page manage appliance and tunnel group page ")
        self.report.be.link(ui_name=self.report.el['link def_manage_app'],section=self.el_section).click(1)
        
        self.step.genStep("add the new tunnel group name")
        self.tree = DynaTree()  
        self.tree.select("%s (%s)" % (self.app['mgmt_addr'], self.app['name'].upper()))
        self.page.be.checkbox(ui_name=self.name,section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel'],ignore_hidden=True).xpath).set(True)
        
        self.add_ch = [['Add'+' ' +self.name]]
        self.table_data = self.page.tb.data(columns = self.page.el['table def_tunnel_ch'])
        self.step.genInfo("add page: %s table data: %s" %(self.add_ch,self.table_data))
        assert_true(assertRecordsEqual(self.add_ch,self.table_data))

        self.step.genStep("click cancel and check the data come back to none")
        self.page.be.button(ui_name=self.page.el['button cancel'],section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel']).xpath).click(1)
        
        assert_true([self.name] not in self.page.tb.data(columns = self.page.el['table def_tunnel_ch']))
        
    def tearDown(self):
        try:
            gmsrest = GmsRest()
            gmsrest.removeApplyTunnelGroups()
            gmsrest.delTunnelGroups()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
