import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_groups,
    pytest.mark.test_avc_app_groups_add_applications
]
class TestAVCAppGroupsAddApplications(SystemVxoaAvcAppGroupsTemp,TestCase):
    """
    VXOA-30805: AVC_App Groups_Add applications to the newly created app-group and verify in CLI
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

    def after(self):
        self.deleteAppGroups()
        self.deleteAppDefinition()

    def test_AVCAppGroupsAddApplications(self):
        self.systemVxoaAvcAppGroupsTemp()
