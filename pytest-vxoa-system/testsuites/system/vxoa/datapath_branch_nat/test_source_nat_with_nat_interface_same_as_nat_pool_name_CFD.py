import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_source_nat_with_nat_interface_same_as_nat_pool_name_CFD
]
class TestSourceNATWithNATInterfaceSameAsNATPoolNameCFD(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-61636:Create source nat for 1:1 map and verify that the source ip address is getting NATed
    author: Anil Rao
    1. Create a tunnel between appliance A and B
    2. Create a NAT pool with name 'lan0'
    3. Use ‘NAT rule’ mentioned above to create a source NAT rule on appliance A
    4. Once the rule the created verify in CLI using command “tunbug nf7”
    5. On Routes page disable “Automatically advertise local LAN subnets” on appliance A
    6. Now add a static route <redacted-ip>/32 without next hop and interface and advertise it to Ecorg Peers
    7. On appliance B verify that <redacted-ip>/32 route is learned from appliance A
    8. Now send ping from tga to tgb.
    8. Use “tunbug 722” “tunbug 723” to see the NAT translation as follows:
       LAN NAT: (type)source-nat (dir)outbound (NAT-IP:NAT-Port)<redacted-ip>:30759 (Orig IP:Orig Port)<redacted-ip>:30759 (intf)2 (prio)20 (init done)yes
    9. verify under flow details that the LAN SNAT will be seen as follows

    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_0013') + "/32")
        self.trans_dst = ""
        self.use_nat_pool = True
        self.nat_ip = (lab_credentials.get('ip_0013'))
        self.pool_subnet = (lab_credentials.get('ip_0013') + "/32")
        self.pool_name = "lan0"
        self.pat = 1
        self.snapshot_path = "/var/opt/tms/snapshots/"
        self.check_snapshot_flag = 1

    def check_snapshots(self, spsession):
        self.step.genStep("Checking snapshots on appliance")
        applianceCliToShell(spsession)
        spsession.execute("cd {}".format(self.snapshot_path))
        output = spsession.execute("ls -ltr *.gz")
        if "No such file or directory" in output:
            status = True
        else:
            self.step.genStep("snapshot file generated: {}".format(output))
            status = False
        applianceShellToCli(spsession)
        assert_true(status)

    def checkRuleCreatedByTunbug(self, spsession):
        pass

    def test_source_nat_with_nat_interface_same_as_nat_pool_name_CFD(self):
        self.systemVxoaBranchNatTemp()
