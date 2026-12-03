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
    pytest.mark.test_source_nat_on_both_appliances,
    pytest.mark.datapath_branch_nat_mini
]
class TestSourceNATOnBothAppliances(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-50262:Create source NAT on both Ecorg appliances and verify that NAT works
    author: Roxanne
    1. Create a tunnel between appliance A and B
    2. Use ‘NAT rule’ mentioned above to create a source NAT rule on appliance A and B
    3. Once the rule the created verify in CLI using command “tunbug nf7”
    4. On Routes page disable “Automatically advertise local LAN subnets” on appliance A and B
    5. add static routes on both appliances for NAT IP
    6. Send ping from tgb to tga and tga to tgb on nat IPs and verify that the NAT translation works using steps mentioned in test case 1
    """
    def init(self):
        self.src_subnet = [self.tgb['datapath_ip']+'/32', self.tga['datapath_ip'] + '/32']
        self.dst_subnet = [self.tga['datapath_ip']+'/32', self.tgb['datapath_ip'] + '/32']
        self.trans_src = [(lab_credentials.get('ip_2396') + "/32"),(lab_credentials.get('ip_0120') + "/32")]
        self.nat_ip = [(lab_credentials.get('ip_2396')),(lab_credentials.get('ip_0120'))]

    def configNATPool(self, sp):
        pass

    def test_source_nat_on_both_appliances(self):
        self.systemVxoaBranchNatTemp()

    def configSubnetSharing(self):
        configLocalSubnetsSharing(self.spsessions[0], status='enable')
        configLocalSubnetsSharing(self.spsessions[1], status='enable')
        time.sleep(10)

    def configNATRule(self, sp):
        for i in range(2):
            self.step.genStep('Configure nat rule on appliance.')
            data = json.loads('{"map1": {"prio": {"%s": {"dir": "%s", "enable": true, "comment": "", "gms_marked": false,"match": {"intf": "lan0", "proto": "any", "src_subnet": "%s","dst_subnet": "%s", "dst_port": ""},"set": {"trans_src": "%s", "trans_dst": "%s", "trans_dport": ""}}}}}'
                              % (self.priority, self.direction, self.src_subnet[i],self.dst_subnet[i], self.trans_src[i], self.trans_dst),object_pairs_hook=OrderedDict)
            appliancePostBySp(RestURL.BRANCH_NAT_RULES, data, self.sps[i])

    def addStaticRoute(self):
        self.step.genStep("Add a static route without next hop and interface and advertise it to Ecorg Peers")
        for i in range(2):
            self.spsessions[i].execute("subnet %s %s" % (self.dst_subnet[i], self.advertize))

    def restoreStaticRoute(self):
        self.step.genStep("Restore static route")
        for i in range(2):
            self.spsessions[i].execute("no subnet %s" % self.dst_subnet[i])

    def sendTraffic(self):
        self.abortTraffic()
        assert_true(self.verifyFlowsCount(0, self.tgb['datapath_ip'], self.tga['datapath_ip']))
        self.step.genStep("Send ping traffic from tgb to tga.")
        self.tgb['tgsess'].execute('nohup ping %s &' % self.tga['datapath_ip'])

        self.step.genStep("Send ping traffic from tga to tgb.")
        self.tga['tgsess'].execute('nohup ping %s &' % self.tgb['datapath_ip'])
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tgb['tgsess'].execute('killall -9 ping')
        self.tga['tgsess'].execute('killall -9 ping')

    def deleteNatRules(self):
        self.step.genStep('Delete nat rule on appliance.')
        for i in range(2):
            applianceRestDeleteBySp(RestURL.NAT_PRIORITY % ("map1", self.priority), self.sps[i])

    def checkRuleCreatedByTunbug(self, sess):
        for i in range(2):
            response = self.spsessions[i].execute("tunbug nf9")
            assert_true(self.direction in response)
            assert_true(self.src_subnet[i].split("/")[0] in response)
            assert_true(self.dst_subnet[i].split("/")[0] in response)

    def checkNatTranslationByTunbug(self):
        for i in range(2):
            applianceCliToShell(self.spsessions[i])
            self.spsessions[i].execute("rm -rf /tmp/cflow*")
            applianceShellToCli(self.spsessions[i])
            self.spsessions[i].execute("tunbug 722")
            response = self.spsessions[i].execute("tunbug 723")
            ret = re.findall(r'LAN NAT  :(.*)', response)[0]
            assert_true(self.direction in ret)
            assert_true(self.nat_type in ret)
            assert_true(self.nat_ip[i] in ret)

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        for i in range(2):
            self.step.genStep("Verify NAT info")
            details = self.getFlowDetailRest(self.nat_ip[i], self.dst_subnet[i].split("/")[0], '0', self.sps[i])['NAT'][self.tab]

            self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
            assert_equal(details['NAT type'], self.nat_type)

            self.step.genInfo(
                "Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
            assert_equal(details['NAT direction'], self.direction)

            self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip[i]))
            assert_equal(details['NAT IP'], self.nat_ip[i])

            self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (
            details['Original IP'], self.src_subnet[i].split("/")[0]))
            assert_equal(details['Original IP'], self.src_subnet[i].split("/")[0])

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