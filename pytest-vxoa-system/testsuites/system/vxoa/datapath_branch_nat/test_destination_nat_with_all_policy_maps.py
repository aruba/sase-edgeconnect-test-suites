import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_destination_nat_with_all_policy_maps
]
class TestDestinationNATWithAllPolicyMaps(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-50266:Verify that all the policy maps (acl,route-map, qos-map, sec-map, opt-map, nat-map) work with destination natted ip addresses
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
        self.trans_dst = self.tgb['datapath_ip'] + '/32'
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2907') + "/32")
        self.beyond9520 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0441')))

    def configAcl(self):
        self.step.genStep("Configure ACL on appliances.")
        self.acl_name = "acl_ip"
        cmd = ["no access-list %s" % self.acl_name]
        list(map(lambda x: self.spsessions[0].execute(x), cmd))
        self.spsessions[0].execute("access-list %s 10 permit matchstr either_ip:%s" % (self.acl_name, self.dst_subnet))

    def configRoutePolicy(self):
        self.step.genStep('Configure Route policy on appliance.')
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute('route-map map1 10 match acl %s' % self.acl_name)
        self.spsessions[0].execute('route-map map1 10 set auto-optimize if-down pass-through')
        time.sleep(3)

    def configQosPolicy(self):
        self.step.genStep('Configure QOS policy on appliance.')
        deleteQoSPolicies(self.spsessions[0])
        self.spsessions[0].execute('qos-map map1 10 match matchstr either_ip:%s' % self.dst_subnet)
        self.spsessions[0].execute('qos-map map1 10 set traffic-class 1 lan-qos trust-lan wan-qos trust-lan')
        time.sleep(3)

    def configOptPolicy(self):
        self.step.genStep('Configure Opt policy on appliance.')
        deleteOptPolicies(self.spsessions[0])
        self.spsessions[0].execute('opt-map map1 10 match matchstr either_ip:%s' % self.dst_subnet)
        self.spsessions[0].execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        time.sleep(3)

    def deleteACLPolicies(self):
        self.spsessions[0].execute("no access-list %s 10" % self.acl_name)

    def configureProtocals(self):
        self.configAcl()
        self.configRoutePolicy()
        self.configQosPolicy()
        self.configOptPolicy()

    def test_destination_nat_with_all_policy_maps(self):
        self.systemVxoaBranchNatTemp()

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.tga['datapath_ip'], self.nat_ip, '0', self.sps[0])

        details = details_all['NAT'][self.tab]

        self.step.genInfo("Verify NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.tgb['datapath_ip']))
        assert_equal(details['Original IP'], self.tgb['datapath_ip'])

        self.step.genInfo("Verify Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

        self.step.genStep("Verify Route policy")
        details = details_all['General']['Route']
        if self.beyond9520:
            exp_pri = 'Enforce Return Path'
            act_pri = details['Priority in Map']
        else:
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
