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
    pytest.mark.test_disable_outbound_nat_vxoa_64786
]
class test_disable_outbound_nat_vxoa_64786(SystemVxoaBranchNatTemp,TestCase):
    """
    Validating VXOA-64786
    LAN to LAN where destination is local (test with outbound and inbound rules --
    only outbound rules will apply, and inbound rules won't apply)
    Since outbound rule is disable hence SNAT should not happen.
    author: Natasha
    """

    def init(self):
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tb_para['ecvb-lan0-ip']+'/32'
        self.trans_src = self.pool_name
        self.priorities = [10, 20, 30,40]
        self.nat_ip = self.pool_subnet.split("/")[0]


    def test_disable_outbound_nat_vxoa_64786(self):
        self.configNATPool(self.sps[0])
        self.configNATRule(self.sps[0])
        time.sleep(5)
        self.sendTraffic()
        self.verifyFlow()


    def configNATRule(self, sp):
        self.step.genStep('Configure nat rule on appliance.')
        data = json.loads('{"map1":{"prio":{"%s":{"dir":"inbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"any","proto":"any","src_subnet":"%s","dst_subnet":"%s","dst_port":""},"set":{"trans_src":"<redacted-ip>/32","trans_dst":"","trans_dport":""}},'
                          '"%s":{"dir":"inbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"any","proto":"any","src_subnet":"%s","dst_subnet":"%s","dst_port":""},"set":{"trans_src":"<redacted-ip>/32","trans_dst":"","trans_dport":""}},'
                          '"%s":{"dir":"inbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"any","proto":"any","src_subnet":"%s","dst_subnet":"%s","dst_port":""},"set":{"trans_src":"<redacted-ip>/32","trans_dst":"","trans_dport":""}},'
                          '"%s":{"dir":"outbound","enable":false,"comment":"","gms_marked":false,"match":{"intf":"any","proto":"any","src_subnet":"%s","dst_subnet":"%s","dst_port":""},"set":{"trans_src":"0","trans_dst":"","trans_dport":""}}}}}'
                          % (int(self.priorities[0]),self.src_subnet, self.dst_subnet, int(self.priorities[1]), self.pool_subnet, self.dst_subnet, int(self.priorities[2]), self.dst_subnet, self.src_subnet,int(self.priorities[3]), self.src_subnet, self.dst_subnet),
            object_pairs_hook=OrderedDict)
        appliancePostBySp(RestURL.BRANCH_NAT_RULES, data, sp)


    def sendTraffic(self):
        self.abortTraffic()
        self.step.genInfo(self.tgb['tgsess'].execute('nohup ping  %s &' % self.tb_para['ecvb-lan0-ip']))


    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.tgb['datapath_ip'],self.tb_para['ecvb-lan0-ip'],'0', self.sps[0])

        details = details_all['NAT'][self.tab]
        if details['No NAT Information'] == '':
            self.step.genInfo("Verifying SNAT is not applicable as NAT policy with priority '40' is disable")
            return True
        else:
            self.step.genInfo("SNAT is not applicable as NAT policy with priority is disable")
            assert_true(False,"SNAT is happening")



    def deleteNatRules(self):
        for i in self.priorities:
            self.step.genStep('Delete nat rule on appliance.')
            applianceRestDeleteBySp(RestURL.NAT_PRIORITY % ("map1", i), self.sps[0])
