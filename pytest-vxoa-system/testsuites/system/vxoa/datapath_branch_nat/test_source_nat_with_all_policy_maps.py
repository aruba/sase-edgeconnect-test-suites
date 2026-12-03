import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_source_nat_with_all_policy_maps
]
class TestSourceNATWithAllPolicyMaps(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-50263:Verify that all the policy maps (acl,route-map, qos-map, sec-map, opt-map, nat-map) work with source natted ip addresses
    author: Roxanne
    """
    def init(self):
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = self.pool_name
        self.use_nat_pool = True

    def configAcl(self):
        self.step.genStep("Configure ACL on appliances.")
        self.acl_name = "acl_ip"
        cmd = ["no access-list %s" % self.acl_name]
        list(map(lambda x: self.spsessions[0].execute(x), cmd))
        self.spsessions[0].execute("access-list %s 10 permit matchstr either_ip:%s" % (self.acl_name, self.pool_subnet))

    def configRoutePolicy(self):
        self.step.genStep('Configure Route policy on appliance.')
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute('route-map map1 10 match acl %s' % self.acl_name)
        self.spsessions[0].execute('route-map map1 10 set auto-optimize if-down pass-through')
        time.sleep(3)

    def configQosPolicy(self):
        self.step.genStep('Configure QOS policy on appliance.')
        deleteQoSPolicies(self.spsessions[0])
        self.spsessions[0].execute('qos-map map1 10 match matchstr either_ip:%s' % self.pool_subnet)
        self.spsessions[0].execute('qos-map map1 10 set traffic-class 1 lan-qos trust-lan wan-qos trust-lan')
        time.sleep(3)

    def configOptPolicy(self):
        self.step.genStep('Configure Opt policy on appliance.')
        deleteOptPolicies(self.spsessions[0])
        self.spsessions[0].execute('opt-map map1 10 match matchstr either_ip:%s' % self.pool_subnet)
        self.spsessions[0].execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        time.sleep(3)

    def deleteACLPolicies(self):
        self.spsessions[0].execute("no access-list %s 10" % self.acl_name)

    def configureProtocals(self):
        self.configAcl()
        self.configRoutePolicy()
        self.configQosPolicy()
        self.configOptPolicy()

    def test_source_nat_with_all_policy_maps(self):
        self.systemVxoaBranchNatTemp()

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.nat_ip, self.dst_subnet.split("/")[0], '0', self.sps[0])

        details = details_all['NAT'][self.tab]

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.src_subnet.split("/")[0]))
        if self.src_subnet.split("/")[1] == 32:
            assert_equal(details['Original IP'], self.src_subnet.split("/")[0])
        else:
            assert_true(ipaddress.ip_address(str(details['Original IP'])) in ipaddress.ip_network(str(self.src_subnet)))

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

        self.step.genStep("Verify Route policy")
        details = details_all['General']['Route']
        exp_pri = '10 (ACL: 10)'
        act_pri = details['Priority in Map (ACL)']
        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (act_pri, exp_pri))
        assert_equal(act_pri, exp_pri)

        self.step.genStep("Verify Qos policy")
        details = details_all['General']['QoS']
        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority in Map'], self.priority))
        assert_equal(int(details['Priority in Map']), self.priority)

        self.step.genStep("Verify Opt policy")
        if "Optimization" in list(details_all['General'].keys()):
            details = details_all['General']['Optimization']
        if "Optimization" in list(details_all.keys()):
            details = details_all['Optimization']['Optimization']

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority in Map'], self.priority))
        assert_equal(int(details['Priority in Map']), self.priority)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings")
            self.abortTraffic()
            deleteTunnel(self.spsessions)
            self.restoreStaticRoute()
            self.deleteNatPools()
            self.deleteNatRules()
            deleteRoutePolicies(self.spsessions[0])
            self.deleteACLPolicies()
            deleteOptPolicies(self.spsessions[0])
            deleteQoSPolicies(self.spsessions[0])
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
