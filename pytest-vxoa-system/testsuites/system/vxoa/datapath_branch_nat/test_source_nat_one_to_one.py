import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_source_nat_one_to_one,
    pytest.mark.datapath_branch_nat_mini
]
class TestSourceNATOneToOne(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-50259:Create source nat for 1:1 map and verify that the source ip address is getting natted
    author: Roxanne
    1. Create a tunnel between appliance A and B
    2. Use ‘NAT rule’ mentioned above to create a source NAT rule on appliance A
    3. Once the rule the created verify in CLI using command “tunbug nf7”
    4. On Routes page disable “Automatically advertise local LAN subnets” on appliance A
    5. Now add a static route <redacted-ip>/32 without next hop and interface and advertise it to Ecorg Peers
    6. On appliance B verify that <redacted-ip>/32 route is learned from appliance A
    7. Now send ping from tgb to tgc.
    8. Use “tunbug 722” “tunbug 723” to see the NAT translation as follows:
       LAN NAT: (type)source-nat (dir)outbound (NAT-IP:NAT-Port)<redacted-ip>:30759 (Orig IP:Orig Port)<redacted-ip>:30759 (intf)2 (prio)20 (init done)yes
    9. verify under flow details that the LAN SNAT will be seen as follows

    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_source_nat_one_to_one(self):
        self.systemVxoaBranchNatTemp()
