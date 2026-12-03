import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_definition,
    pytest.mark.test_avc_app_definition_traffic_to_tcp_port
]
class TestAVCAppDefinitionTrafficToTCPPort(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    VXOA-30204: AVC_App Definition_TCP port_Create, Change, Disable, Delete
    author: jli
    """

    def init(self):
        self.app_definition_type = self.drive_data['app_definition_type'][2]
        self.port = 1011
        self.protocol = 6
        self.protocol_name = "tcp_port_test"
        self.protocol_desc = "test_TCP_Port"

    def before(self):
        self.configRoutePolicy()
        self.addLanRoutes()

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr protocol:tcp,either_port:%s' % self.port)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def changeAppDefinition(self):
        self.step.genStep("Change the optional field for TCP ports like name, notes...")
        self.app_definition_type = self.drive_data['app_definition_type'][2]
        self.port = 1011
        self.protocol = 6
        self.protocol_name = "tcp_changeName"
        self.protocol_desc = "test_TCP_Port_changDesc"
        port_protocol_data = {
            "port": self.port,
            "protocol": self.protocol,
            "name": self.protocol_name,
            "description": self.protocol_desc,
            "priority": 50,
            "disabled": False
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol), port_protocol_data)

        self.step.genInfo("Check the optional field for TCP ports like name, notes...")
        self.verifyPortProtocolOnGMS()
        self.verifyPortProtocolOnAppliance()

    def after(self):
        self.deleteLanRoutes()

    def test_AVCAppDefinitionTrafficToTCPPort(self):
        self.systemVxoaAvcAppDefinitionTemp()
