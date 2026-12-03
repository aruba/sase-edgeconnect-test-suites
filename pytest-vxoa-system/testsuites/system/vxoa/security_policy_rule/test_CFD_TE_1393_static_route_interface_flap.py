import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.appliancerestsession import RestURL
from api.common.appliancerestsession import appliancePostBySp
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.security_policy_rule_check,
    pytest.mark.test_CFD_TE_1393_static_route_interface_flap
]
class test_CFD_TE_1393_static_route_interface_flap(unittest.TestCase):
    """
    TE-1393: VXOA-77230 : Static route does not come up after an interface flap automation

    author: nikhitha
    Feature Name: Routing
    Support From: <redacted-ip>+

    Test Steps:
        1. Create a static route out of lan0
        2. Shutdown the lan0 interface
        3. Check the lan0 interface to see if Admin is Not Up and verify static route is Down
        4. Bring up the lan0 interface again
        5. Check the lan0 interface to see if Admin is Up again and verify static route is UP again

    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sps = ApMgmGlobals.getallAppliance()
        self.ecvc = self.sps[2]
        self.app_sess = ApplianceSession(self.ecvc)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgc1_eth1 = self.tb_para['tgc1-eth1']
        self.ecvc_lan0 = self.tb_para['ecvc-lan0-ip']
        self.subnet = ('.'.join(self.ecvc_lan0.split('.')[:3])) + '.50/32'

    def test_CFD_TE_1393_static_route_interface_flap(self):
        self.step.genStep("Create a static route out of lan0")
        rest_data = applianceGetBySp(RestURL.SUBNETS3_CONFIGURED, self.ecvc)
        if not rest_data:
            rest_data['prefix'] = {}
        route_data = {
          "self": self.subnet,
              "nhop": {
                self.tgc1_eth1: {
                  "interface": {
                    "lan0": {
                      "comment": "",
                      "dir": "ANY",
                      "gms_marked": False,
                      "metric": 50
                    }
                  }
                }
              }
        }
        rest_data['prefix'][self.subnet] = route_data
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, rest_data, self.ecvc)
        time.sleep(15)

        self.step.genStep("Check if the static route is created and state is UP")
        rest_data = applianceGetBySp(RestURL.SUBNETS3_ALL, self.ecvc)['subnets']['entries']
        route_flag = False
        for route in rest_data:
            if route['state']['nextHop'] == self.tgc1_eth1 and route['state']['prefix'] == self.subnet:
                assert_equal(route['state']['state'], 'UP')
                route_flag = True
                break
        assert_true(route_flag)
        self.step.genInfo('Static Route created and is UP')

        self.step.genStep("Login to Appliance CLI and check the lan0 interface")
        res = self.app_sess.execute('sh int lan0')
        parts = res.split('\n')
        assert_true('yes' in parts[2])
        self.step.genInfo(res)
        self.step.genInfo('Admin is Up')

        self.step.genStep("Shutdown the lan0 interface")
        self.app_sess.execute('interface lan0 shutdown')
        time.sleep(15)
        self.step.genInfo('lan0 interface is shutdown')

        self.step.genStep("Check the lan0 interface to see if Admin is Not UP")
        res = self.app_sess.execute('sh int lan0')
        parts = res.split('\n')
        assert_true('no' in parts[2])
        self.step.genInfo(res)
        self.step.genInfo('Admin is Not Up')

        self.step.genStep("Check if the static route state is Down")
        rest_data = applianceGetBySp(RestURL.SUBNETS3_ALL, self.ecvc)['subnets']['entries']
        for route in rest_data:
            if route['state']['nextHop'] == self.tgc1_eth1 and route['state']['prefix'] == self.subnet:
                assert_equal(route['state']['state'], 'DOWN')
                self.step.genInfo('Static Route is DOWN')
                break

        self.step.genStep("Bring up the lan0 interface again")
        self.app_sess.execute('no interface lan0 shutdown')
        time.sleep(15)

        self.step.genStep("Check the lan0 interface to see if Admin is Up again")
        res = self.app_sess.execute('sh int lan0')
        parts = res.split('\n')
        assert_true('yes' in parts[2])
        self.step.genInfo(res)
        self.step.genInfo('Admin is Up again')

        self.step.genStep("Check if the static route state is UP again")
        rest_data = applianceGetBySp(RestURL.SUBNETS3_ALL, self.ecvc)['subnets']['entries']
        for route in rest_data:
            if route['state']['nextHop'] == self.tgc1_eth1 and route['state']['prefix'] == self.subnet:
                assert_equal(route['state']['state'], 'UP')
                self.step.genInfo('Static Route is UP again')
                break

    def tearDown(self):
        try:
            self.step.genStep("Remove the static route if present")
            rest_data = applianceGetBySp(RestURL.SUBNETS3_CONFIGURED, self.ecvc)
            if rest_data:
                rest_data['prefix'].pop(self.subnet_mask, None)
                appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, rest_data, self.ecvc)
                self.step.genInfo("Static Route deleted")
            else:
                self.step.genInfo('No routes present')
            self.step.genStep("Verify if lan0 is up. If not bring it up")
            res = self.app_sess.execute('sh int lan0')
            parts = res.split('\n')
            if 'no' in parts[2]:
                self.app_sess.execute('no interface lan0 shutdown')
            self.step.genStep("Close Appliance Session")
            res = self.app_sess.close()
            self.step.genInfo("Appliance Session Closed")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


