import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_int_passthrough_shape,
    pytest.mark.test_tc10_sa_map_passthrough_unshaped
]
class TestSaMapPassthroughUnshaped(SystemVxoaIntPassthroughShapeTemp, TestCase):
    """
    VXOA-52175: Validate passthrough unshaped traffic shaping with sa-map.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga']
        self.flow_count = 1
        self.sp = self.sps[2]
        self.udp_ports=['500']
        self.ports=['500']
        self.tunnelUpCount = 7


    def test_tc10_sa_map_passthrough_unshaped(self):
        self.systemVxoaIntPassShape(overlay='bestroutefb', enable_wan_shaper=True, disable_int_shaper=True, send_passthrough_traffic=True, verify_qos_shaping=False, verify_sa=True)
        self.tunnelUpCount = 8
        self.udp_ports = ['5781', '1503', '5631', '2401']