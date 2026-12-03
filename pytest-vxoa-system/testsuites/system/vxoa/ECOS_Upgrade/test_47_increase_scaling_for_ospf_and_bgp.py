import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test47_increase_scaling_for_ospf_and_bgp,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_2_10_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0419') + "_95007"), reason='Test disabled for this version')
]
class test47_increase_scaling_for_ospf_and_bgp(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: Increase in Scaling for OSPF and BGP Neighbor

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version = os.environ['VXOA_BRANCH']
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.vrs_name = ['VR8']
        self.sps_name = []
        self.tgs_name = []
        self.sub_interfaces = self.drive_data['sub_interfaces']
        self.vlan = self.drive_data['vlan']
        self.peer_ip = self.drive_data['peer_ip']
        # self.spsessions = [ApplianceSession(x) for x in self.sps_name]
        self.segment_id = self.drive_data['segment_id']


    def test47_increase_scaling_for_ospf_and_bgp(self):
        self.sps_name = ['ecvc2']
        self.vrs_name = ['VR8']
        self.init()
        self.step.genStep('Validate all BGP are in established state')
        peers_state = self.getBgpPeersStateOnSp(self.sps[0],peer_ips=self.peer_ip)
        all_bgp_state = False
        if len(peers_state) == len(self.peer_ip) and set(['Established']) == set(peers_state):
            all_bgp_state = True
        assert all_bgp_state, "bgp state is not establised for all the peers"

        self.step.genStep('Validate all OSPF are in established state')
        neighbors_state = self.getOspfNeighborsState(self.sps[0],neighbors = self.peer_ip)
        all_ospf_neighbour_state = False
        if len(neighbors_state) <= 20 and set(['Full']) == set(neighbors_state):
            all_ospf_neighbour_state = True
        assert all_ospf_neighbour_state, "ospf state is not FULL for all the peers"




    def tearDown(self):
        pass
