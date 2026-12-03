import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_groups,
    pytest.mark.test_avc_app_groups_traffic_tunbug
]
class TestAVCAppGroupsTrafficTunbug(SystemVxoaAvcAppGroupsTemp,TestCase):
    """
    VXOA-30806: AVC_App Groups_Send the traffic through the app group and verify that the app group is displayed in tunbug 722; tunbug 723
    author: jli
    """

    def init(self):
        self.port = 1011
        self.protocol = 6
        self.application_name = "tcp_port_new"
        self.protocol_desc = "tcp_port_new"

        self.app_group_name = "test_new_app_group"

    def before(self):
        self.createPortProtocol()
        self.verifyPortProtocolOnGMS()
        self.verifyPortProtocolOnAppliance()

        self.createAppGroups()
        self.verifyUserDefinitionAppGroups()

        self.sentTraffic()

        self.getTunbug()

    def after(self):
        self.step.genStep('Abort traffic...')
        abortSendTrafficsByIperf(self.tgb, self.tga)

        self.deleteAppGroups()
        self.deleteAppDefinition()


    def test_AVCAppGroupsTrafficTunbug(self):
        self.systemVxoaAvcAppGroupsTemp()
