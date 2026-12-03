import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_details_edit_cancel
]
class TestDeploymentTabDetailsEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in Deployment - Details Tab works well.
    author: yizhang
    """
    def init(self):
        self.report = DeploymentTab(False)
        self.report.vel = self.report.be.el['vxoa_conf_deployment']
    
    def before(self):
        self.step.genStep('Click on button "%s" to change view.' % self.report.el['button def_details'])
        self.report.be.button(ui_name=self.report.el['button def_details']).click(1)
    
    def config(self):
        self.interface_sec = self.report.be.icon(attr=self.report.vel['icon bridge_layout']).loc.find_element_by_xpath(".//div[@class='physicalIf']")
        self.next_hop_sec = self.report.be.icon(attr=self.report.vel['icon bridge_layout']).loc.find_element_by_xpath(".//div[@class='wanContainer']")
        self.ip = self.report.be.inputbox(section=self.interface_sec)
        self.nexthop = self.report.be.inputbox(section=self.next_hop_sec)
        ip_prefix = re.findall(r'.*\.', genIpAddr()[0])[0]
        ip_val = "%s20/24" % ip_prefix
        nexthop_val = "%s1" % ip_prefix
        self.ip.set(ip_val)
        self.nexthop.set(nexthop_val)
    
    def getSettings(self):
        self.interface_sec = self.report.be.icon(attr=self.report.vel['icon bridge_layout']).loc.find_element_by_xpath(".//div[@class='physicalIf']")
        self.next_hop_sec = self.report.be.icon(attr=self.report.vel['icon bridge_layout']).loc.find_element_by_xpath(".//div[@class='wanContainer']")
        self.ip = self.report.be.inputbox(section=self.interface_sec)
        self.nexthop = self.report.be.inputbox(section=self.next_hop_sec)
        settings = [self.ip.value, self.nexthop.value]
        return settings
    
    def test_DeploymentTabDetailsEditCancel(self):
        self.gmsEditCancelTemp()
