import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress
from collections import OrderedDict

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_lantolan_srclocal_inbound_with_interface_lan0_vxoa_64786
]
class test_lantolan_srclocal_inbound_with_interface_lan0_vxoa_64786(SystemVxoaBranchNatTemp,TestCase):
    """
    Validating VXOA-64786
    LAN to LAN where destination is local (test with outbound and inbound -- only Inbound rules will apply, and outbound rules won't apply)
    author: Natasha
    """

    def init(self):
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.src_subnet = self.tb_para['ecvb-lan0-ip']+'/32'
        self.dst_subnet = self.tgb['datapath_ip']+'/32'
        self.trans_src = self.pool_name
        self.priorities = [10, 20, 30,40]
        self.nat_ip = self.pool_subnet.split("/")[0]
        self.direction = "inbound"


    def test_lantolan_srclocal_inbound_with_interface_lan0_vxoa_64786(self):
        self.configNATPool(self.sps[0])
        self.configNATRule(self.sps[0])
        time.sleep(5)
        self.sendTraffic()
        #self.checkNatTranslationByTunbug()
        self.verifyFlow()


    def configNATRule(self, sp):
        self.step.genStep('Configure nat rule on appliance.')
        data = json.loads('{"map1":{"prio":{"%s":{"dir":"outbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"lan0","proto":"any","src_subnet":"%s","dst_subnet":"%s","dst_port":""},"set":{"trans_src":"<redacted-ip>/32","trans_dst":"","trans_dport":""}},'
                          '"%s":{"dir":"outbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"lan0","proto":"any","src_subnet":"%s","dst_subnet":"%s","dst_port":""},"set":{"trans_src":"<redacted-ip>/32","trans_dst":"","trans_dport":""}},'
                          '"%s":{"dir":"outbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"lan0","proto":"any","src_subnet":"%s","dst_subnet":"%s","dst_port":""},"set":{"trans_src":"<redacted-ip>/32","trans_dst":"","trans_dport":""}},'
                          '"%s":{"dir":"inbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"any","proto":"any","src_subnet":"%s","dst_subnet":"%s","dst_port":""},"set":{"trans_src":"0","trans_dst":"","trans_dport":""}}}}}'
                          % (int(self.priorities[0]),self.src_subnet, self.dst_subnet, int(self.priorities[1]), self.pool_subnet, self.dst_subnet, int(self.priorities[2]), self.dst_subnet, self.src_subnet,int(self.priorities[3]), self.src_subnet, self.dst_subnet),
            object_pairs_hook=OrderedDict)
        appliancePostBySp(RestURL.BRANCH_NAT_RULES, data, sp)


    def sendTraffic(self):
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("killall ping")
        self.spsessions[0].execute('ping  %s &' % self.tgb['datapath_ip'])


    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.tb_para['ecvb-lan0-ip'],self.tgb['datapath_ip'],'0', self.sps[0])
        self.spsessions[0].execute("killall ping")
        details = details_all['NAT'][self.tab]
        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.src_subnet.split("/")[0]))
        if self.src_subnet.split("/")[1] == 32:
            assert_equal(details['Original IP'], self.src_subnet.split("/")[0])
        else:
            assert_true(ipaddress.ip_address(str(details['Original IP'])) in ipaddress.ip_network(
            str(self.src_subnet)))

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        assert_equal(int(details['Priority']),self.priorities[3])

    def deleteNatRules(self):
        for i in self.priorities:
            self.step.genStep('Delete nat rule on appliance.')
            applianceRestDeleteBySp(RestURL.NAT_PRIORITY % ("map1", i), self.sps[0])
