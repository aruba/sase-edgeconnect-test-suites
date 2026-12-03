import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_definition,
    pytest.mark.test_avc_app_definition_traffic_to_domain_name,
    pytest.mark.skip()
]
class TestAVCAppDefinitionTrafficToDomainName(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    VXOA-30228: AVC_App Definition_Domain Name_Create, Change, Disable, Delete
    author: jli
    """

    def init(self):
        self.app_definition_type = self.drive_data['app_definition_type'][3]
        self.domain = self.drive_data['domain'][0]
        self.domain_name = "towords"
        self.domain_desc = "www.towords.com"
        self.port = self.drive_data['dns_name'][1]
        self.tga['tgsess'].execute('ip route add default via %s dev eth0' % self.drive_data['internet_ip'][0])  # <redacted-ip>
        self.tgb['tgsess'].execute('ip route add default via %s dev eth1' % self.tb_para['SP2_LAN0'])

    def changeAppDefinition(self):
        self.step.genStep("Change the optional field for Domain Name like name, notes...")
        self.app_definition_type = self.drive_data['app_definition_type'][3]
        self.domain = self.drive_data['domain'][0]
        self.domain_name = "towords_changename"
        self.domain_desc = "www.towords.com_changedesc"
        self.port = self.drive_data['dns_name'][1]
        domain_name_data = {
            "domain": self.domain,
            "name": self.domain_name,
            "description": self.domain_desc,
            "priority": 75,
            "disabled": False
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_POST % self.domain, domain_name_data)

        self.step.genInfo("Check the optional field for Domain Name like name, notes...")
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()

    def before(self):
        self.setBoostBandwidth('4000')
        self.configRoutePolicy()
        self.addLanRoutes()

    def after(self):
        self.deleteLanRoutes()

    def test_AVCAppDefinitionTrafficToDomainName(self):
        self.systemVxoaAvcAppDefinitionTemp()
