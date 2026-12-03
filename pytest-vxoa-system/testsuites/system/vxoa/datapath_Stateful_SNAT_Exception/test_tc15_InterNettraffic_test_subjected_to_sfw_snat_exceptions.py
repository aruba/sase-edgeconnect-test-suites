import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Stateful_SNAT_exceptions,
    pytest.mark.test_tc15_InterNettraffic_test_subjected_to_sfw_snat_exceptions
]
class test_tc15_InterNettraffic_test_subjected_to_sfw_snat_exceptions(SystemVxoaSystemStatefulSNATexceptionTemp, TestCase):
    """
    VXOA-xxxx: Correct Address group is set as exception filter in System Information page, verify traffic is passed from an IP from the
    address group =>    SNAT exceptions are applied
    Author: Natasha
    Category/group: Stateful_SNAT_exceptions
    Feature: Stateful SNAT exceptions
    Supported version: 9.5.x
    Verify that flows sourced from IPs contained within the Stateful-SNAT Exception Address Group to internet are not subjected to the Stateful-SNAT mechanism.
    """

    def before(self):
        self.gmsrest = GmsRest()
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepk = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        self.data = {"name": "TestAG",
                "type": "AG",
                "rules": [{"includedIPs": [self.tb_params['TGA-ETH1']],
                           "excludedIPs": [],
                           "includedGroups": [],
                           "comment": "Added by automation for scale testing"}]}


    def test_tc15_InterNettraffic_test_subjected_to_sfw_snat_exceptions(self):
        self.before()
        self.step.genStep("Change Firewall mode of appliance in deployment page to Stateful+SNAT")
        self.configureFirewallModeUnderDeployment(self.sp1,wan_interfaces='wan1',f_mode=3)
        time.sleep(30)
        self.step.genStep("Create Address Group")
        self.configureAddressGroup(data=self.data)
        time.sleep(30)
        self.step.genStep("Correct Address group is set as exception filter in System Information page")
        ret_a1 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk)
        ret_a1['sfw_snat_exceptions']= 'TestAG'
        post_rest = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk, ret_a1)
        time.sleep(60)
        self.step.genStep("Send Traffic from TGA eth1 to TGB eth1 interface")
        self.sendTraffic(self.tgs[0],(lab_credentials.get('ip_0385')))
        assert_true(self.verifyFlow())

    def sendTraffic(self,tg,dst_ip):
        tg['tgsess'].execute("killall -9 ping")
        tg['tgsess'].execute("nohup ping  -I eth1 %s  &" % dst_ip)

    def verifyFlow(self):
        self.step.genStep("Reset flows in appliances")
        self.spsession.execute("active-flows reset-all")
        time.sleep(20)
        self.spsession.execute("active-flows reset-all")
        time.sleep(20)
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.tb_params['TGA-ETH1'], (lab_credentials.get('ip_0385')), '0', self.sp1)

        details = details_all['NAT'][self.tab]
        if ((details['No NAT Information'] == '') and (details['Stateful-SNAT-Exception'] == 'Yes')):
            return True
        else:
            self.step.genInfo("SNAT is not applicable as SNAT filter exception IP is in AG")
            return False

    def tearDown(self):
        try:
            self.step.genStep("TearDown started")
            self.step.genStep("Abort traffic in tg's")
            self.abortTraffic(self.tgs[0])

            self.step.genStep("Reset flows in appliances")
            self.spsession.execute("active-flows reset-all")

            self.step.genStep("Remove Stateful-SNAT exceptions filter")
            ret_a2 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk)
            ret_a2['sfw_snat_exceptions'] = ''
            post_rest = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk, ret_a2)
            time.sleep(30)
            self.step.genStep("delete Address group")
            self.deleteAddressGroup(name=self.data["name"])
            time.sleep(30)
            self.spsession.close()
            #logger.info("closing sp session done")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
