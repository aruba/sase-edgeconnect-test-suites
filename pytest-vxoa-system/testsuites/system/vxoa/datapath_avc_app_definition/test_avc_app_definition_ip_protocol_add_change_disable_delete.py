import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_definition,
    pytest.mark.test_avc_app_definition_ip_protocol_add_change_disable_delete
]
class TestAVCAppDefinitionIPProtocolAddChangeDisableDelete(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    VXOA-30423: AVC_App Definition_IP Protocol_Create, Change, Disable, Delete
    author: jli
    """

    def init(self):
        self.port = 0
        self.protocol = 200
        self.protocol_name = "test_ip_protocol"
        self.protocol_desc = "test_ip_protocol"
        self.app_definition_type = self.drive_data['app_definition_type'][0]

    def changeAppDefinition(self):
        self.step.genStep("Change the optional field for IP Protocol like name, notes...")
        self.app_definition_type = self.drive_data['app_definition_type'][0]
        self.port = 0
        self.protocol = 200
        self.protocol_name = "test_ip_protocol_changname"
        self.protocol_desc = "test_ip_protocol_changenotes"
        port_protocol_data = {
            "port": self.port,
            "protocol": self.protocol,
            "name": self.protocol_name,
            "description": self.protocol_desc,
            "priority": 50,
            "disabled": False
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol), port_protocol_data)

        self.step.genInfo("Check the optional field for IP Protocol like name, notes...")
        self.verifyPortProtocolOnGMS()
        self.verifyPortProtocolOnAppliance()


    def test_AVCAppDefinitionIPProtocolAddChangeDisableDelete(self):
        self.systemVxoaAvcAppDefinitionTemp()
