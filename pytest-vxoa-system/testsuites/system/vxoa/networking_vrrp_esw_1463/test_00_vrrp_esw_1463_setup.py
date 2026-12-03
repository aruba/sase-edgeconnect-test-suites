import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_esw_1463,
    pytest.mark.test_00_vrrp_esw_1463_setup
]
class test00VrrpEsw1463Setup(SystemVxoaVRRPTempESW1463, TestCase):
    """
    Steps:--
        1. Configure EdgeHA
        2. Create a Business Intent Overlay
        3. Apply the Overlay on appliances ECVA and ECVB

    Jira Id :-- VXOA-79785
    author: vikas
    Category/group:VRRP
    Feature:VRRP
    CFD: TE-1357
    Supported version: <redacted-ip>


    """
    def setUp(self):
        self.init()
        self.ha_link = 'lan1'
        self.ha_localIP = self.drive_data['ha_localIP'][0]
        self.ha_peerIP = self.drive_data['ha_peerIP'][0]
        self.haSyncInterface = self.drive_data['haSyncInterface'][0]
        self.ha_subnet = self.drive_data['ha_subnet'][0]
        self.ha_mask = self.drive_data['ha_mask'][0]
        self.ha_vlanStart = self.drive_data['ha_vlanStart'][0]
        self.segments_used = self.drive_data['all_segments']
        self.zones_used = self.drive_data['all_zones']

    def test_00_vrrp_esw_1463_setup(self):
        self.configHA()
        self.createBIO()
        self.applyBIO()
        self.enable_vrf()
        self.add_segments(self.segments_used)
        self.add_zones(self.zones_used)


    def tearDown(self):
        try:
            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
