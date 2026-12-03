import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from collections import OrderedDict
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_destination_nat_on_both_appliances
]
class TestDestinationNATOnBothAppliances(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53350: Verify dnat works for sp-sp traffic
    author: Roxanne
    """
    def init(self):
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"
        self.direction = "inbound"
        self.src_subnet = ("0.0.0.0/0")
        #self.dst_subnet = ["<redacted-ip>/32","<redacted-ip>/32"]
        self.dst_subnet = [(lab_credentials.get('ip_2907') + "/32"), (lab_credentials.get('ip_2910') + "/32")]
        self.lan_nexthop = [self.tb_para['tgb1-eth1'], self.tb_para['tga1-eth1']]
        self.trans_src = ""
        self.trans_dst = [self.tgb['datapath_ip']+'/32', self.tga['datapath_ip'] + '/32']
        #self.nat_ip = ["<redacted-ip>", "<redacted-ip>"]
        self.nat_ip = [(lab_credentials.get('ip_2907')), (lab_credentials.get('ip_2910'))]
        self.traffic_src = [self.tga['datapath_ip'], self.tgb['datapath_ip']]

    def configNATPool(self, sp):
        pass

    def test_destination_nat_on_both_appliances(self):
        self.systemVxoaBranchNatTemp()

    def configSubnetSharing(self):
        configLocalSubnetsSharing(self.spsessions[0], status='enable')
        configLocalSubnetsSharing(self.spsessions[1], status='enable')
        time.sleep(10)

    def configNATRule(self, sp):
        for i in range(2):
            self.step.genStep('Configure nat rule on appliance.')
            data = json.loads('{"map1": {"prio": {"%s": {"dir": "%s", "enable": true, "comment": "", "gms_marked": false,"match": {"intf": "%s", "proto": "any", "src_subnet": "%s","dst_subnet": "%s", "dst_port": ""},"set": {"trans_src": "%s", "trans_dst": "%s", "trans_dport": ""}}}}}'
                              % (self.priority, self.direction, self.interface, self.src_subnet,self.dst_subnet[i], self.trans_src, self.trans_dst[i]),object_pairs_hook=OrderedDict)
            appliancePostBySp(RestURL.BRANCH_NAT_RULES, data, self.sps[i])

    def addStaticRoute(self):
        self.step.genStep("Add a static route without next hop and interface and advertise it to Ecorg Peers")
        for i in range(2):
            #self.spsessions[i].execute("subnet %s %s" % (self.dst_subnet[i], self.advertize))
            self.spsessions[i].execute("subnet %s segment Default nexthop %s interface lan0 %s" % (self.dst_subnet[i], self.lan_nexthop[i], self.advertize))

    def restoreStaticRoute(self):
        self.step.genStep("Restore static route")
        for i in range(2):
            #self.spsessions[i].execute("no subnet %s" % self.dst_subnet[i])
            self.spsessions[i].execute("no subnet %s segment Default nexthop %s interface lan0" % (self.dst_subnet[i], self.lan_nexthop[i]))

    def sendTraffic(self):
        self.abortTraffic()
        assert_true(self.verifyFlowsCount(0, self.tga['datapath_ip'], self.nat_ip[0]))
        self.step.genStep("Send ping traffic from tga to nat ip.")
        self.step.genInfo(self.tga['tgsess'].execute('nohup ping %s &' % self.nat_ip[0]))
        time.sleep(3)

        self.step.genStep("Send ping traffic from tgb to nat ip.")
        self.step.genInfo(self.tgb['tgsess'].execute('nohup ping %s &' % self.nat_ip[1]))
        time.sleep(60)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tga['tgsess'].execute('killall -9 ping')
        self.tgb['tgsess'].execute('killall -9 ping')

    def deleteNatRules(self):
        self.step.genStep('Delete nat rule on appliance.')
        for i in range(2):
            applianceRestDeleteBySp(RestURL.NAT_PRIORITY % ("map1", self.priority), self.sps[i])

    def checkRuleCreatedByTunbug(self, sess):
        for i in range(2):
            response = self.spsessions[i].execute("tunbug nf9")
            assert_true(self.direction in response)
            assert_true(self.src_subnet.split("/")[0] in response)
            assert_true(self.dst_subnet[i].split("/")[0] in response)

    def checkNatTranslationByTunbug(self):
        for i in range(2):
            self.spsessions[i].execute("tunbug 722")
            response = self.spsessions[i].execute("tunbug 723")
            ret = re.findall(r'LAN NAT  :(.*)', response)[0]
            assert_true(self.direction in ret)
            assert_true(self.nat_type in ret)
            assert_true(self.nat_ip[i] in ret)

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        for i in range(2):
            details = self.getFlowDetailRest(self.traffic_src[i], self.nat_ip[i], '0', self.sps[i])['NAT'][self.tab]

            self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
            assert_equal(details['NAT type'], self.nat_type)

            self.step.genInfo(
                "Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
            assert_equal(details['NAT direction'], self.direction)

            self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip[i]))
            assert_equal(details['NAT IP'], self.nat_ip[i])

            self.step.genInfo(
                "Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.trans_dst[i].split("/")[0]))
            assert_equal(details['Original IP'], self.trans_dst[i].split("/")[0])

            self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
            assert_equal(int(details['Priority']), self.priority)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings")
            self.abortTraffic()
            deleteTunnel(self.spsessions)
            self.restoreStaticRoute()
            self.deleteNatPools()
            self.deleteNatRules()
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)