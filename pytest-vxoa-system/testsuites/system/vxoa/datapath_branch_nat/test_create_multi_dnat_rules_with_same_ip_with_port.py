import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from collections import OrderedDict

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_create_multi_dnat_rules_with_same_ip_with_port
]
class TestCreateMultiDnatRulesWithSameIPWithPort(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53352: Create multiple d-nat rules with same ip address with port and verify that it works
    author: Roxanne
    """
    def init(self):
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"
        self.direction = "inbound"
        self.src_subnet = ("0.0.0.0/0")
        #self.dst_subnet = "<redacted-ip>/32"
        self.dst_subnet = (lab_credentials.get('ip_2907') + "/32")
        self.nat_ip = (lab_credentials.get('ip_2907'))
        self.trans_src = ""
        self.trans_dst = self.tgb['datapath_ip']+'/32'
        self.dst_port = "6001"
        self.trans_dport = "5001"
        self.proto = "tcp"
        self.prioritys = [10, 20, 30]

    def configNATPool(self, sp):
        pass

    def test_create_multi_dnat_rules_with_same_ip_with_port(self):
        self.systemVxoaBranchNatTemp()

    def configNATRule(self, sp):
        self.step.genStep('Configure nat rule on appliance.')
        data = json.loads(('{"map1":{"prio":{"%s":{"dir":"inbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"any","proto":"%s","src_subnet":"0.0.0.0/0","dst_subnet":"%s","dst_port":"%s"},"set":{"trans_dst":"%s","trans_dport":"%s"}},"%s":{"dir":"inbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"any","proto":"%s","src_subnet":"0.0.0.0/0","dst_subnet":"%s","dst_port":"%s"},"set":{"trans_dst":"%s","trans_dport":"%s"}},"%s":{"dir":"inbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"any","proto":"%s","src_subnet":"0.0.0.0/0","dst_subnet":"%s","dst_port":"%s"},"set":{"trans_dst":"%s","trans_dport":"%s"}}}}}')
                          % (int(self.prioritys[0]),self.proto, self.dst_subnet, self.dst_port, self.trans_dst,self.trans_dport, int(self.prioritys[1]), self.proto, self.dst_subnet, self.dst_port, self.trans_dst, self.trans_dport, int(self.prioritys[2]), self.proto, self.dst_subnet, self.dst_port, self.trans_dst, self.trans_dport),
            object_pairs_hook=OrderedDict)
        appliancePostBySp(RestURL.BRANCH_NAT_RULES, data, sp)

    def deleteNatRules(self):
        self.step.genStep('Delete nat rule on appliance.')
        for i in range(3):
            applianceRestDeleteBySp(RestURL.NAT_PRIORITY % ("map1", self.prioritys[i]), self.sps[0])

    def sendTraffic(self):
        self.tgb['tgsess'].execute('nohup iperf -s -p %s &' % self.trans_dport)
        self.tga['tgsess'].execute(
            'nohup iperf -c %s -t 1000 -b 10.000000M -p %s &' % (self.nat_ip, self.dst_port))
        self.step.genStep("Send traffic already")
        time.sleep(60)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tga['tgsess'].execute('pkill -9 iperf')
        self.tgb['tgsess'].execute('pkill -9 iperf')

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.tga['datapath_ip'], self.nat_ip, self.dst_port, self.sps[0])
        details = details_all['NAT'][self.tab]
        self.step.genInfo(
                "Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.tgb['datapath_ip']))
        assert_equal(details['Original IP'], self.tgb['datapath_ip'])

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo(
            "Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

        self.step.genInfo(
            "Verify Original Port: Actual: %s, Expected: %s." % (details['Original Port'], self.trans_dport))
        assert_equal(details['Original Port'], self.trans_dport)

        self.step.genInfo("Verify  NAT Port: Actual: %s, Expected: %s." % (details['NAT Port'], self.dst_port))
        assert_equal(details['NAT Port'], self.dst_port)

        tx_action = details_all['General']['Route']['Tx Action']
        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (tx_action, self.tunnel_names[0]))
        assert_equal(tx_action, self.tunnel_names[0])