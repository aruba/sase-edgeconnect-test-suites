import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_groups,
    pytest.mark.test_avc_app_groups_traffic_qos
]
class TestAVCAppGroupsTrafficQos(SystemVxoaAvcAppGroupsTemp,TestCase):
    """
    VXOA-30826: AVC_App Groups_Create qos-map with app-group using CLI commands and verify it
    author: jli
    """

    def init(self):
        self.port = 1011
        self.protocol = 6
        self.application_name = "tcp_port_new"
        self.protocol_desc = "tcp_port_new"

        self.app_group_name = "test_new_app_group"
        self.policy = 'QoS'

    def before(self):
        self.createPortProtocol()
        self.verifyPortProtocolOnGMS()
        self.verifyPortProtocolOnAppliance()

        self.createAppGroups()
        self.verifyUserDefinitionAppGroups()

        self.configQosPolicy()
        self.configRoutePolicy()
        self.addLanRoutes()

        self.sentTraffic()
        self.verifyFlowDetails()

    def after(self):
        self.step.genStep('Abort traffic...')
        abortSendTrafficsByIperf(self.tgb, self.tga)

        self.deleteLanRoutes()
        self.step.genStep('Delete route policy on both appliance')
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])

        self.step.genStep('Delete Qos policy on both appliance')
        deleteQoSPolicies(self.spsessions[0])
        deleteQoSPolicies(self.spsessions[1])

        self.deleteAppGroups()
        self.deleteAppDefinition()

    def test_AVCAppGroupsTrafficQos(self):
        self.systemVxoaAvcAppGroupsTemp()
