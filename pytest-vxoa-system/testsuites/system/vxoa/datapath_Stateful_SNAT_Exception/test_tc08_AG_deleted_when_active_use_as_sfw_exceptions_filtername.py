import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Stateful_SNAT_exceptions,
    pytest.mark.test_tc08_AG_deleted_when_active_use_as_sfw_exceptions_filtername
]
class test_tc08_AG_deleted_when_active_use_as_sfw_exceptions_filtername(SystemVxoaSystemStatefulSNATexceptionTemp, TestCase):
    """
    VXOA-xxxx: Address group is deleted when in active use as exceptions filtername - Treated as Incorrect Address group =>
    Author: Natasha
    Category/group: Stateful_SNAT_exceptions
    Feature: Stateful SNAT exceptions
    Supported version: 9.5.x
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


    def test_tc08_AG_deleted_when_active_use_as_sfw_exceptions_filtername(self):
        self.before()
        self.step.genStep("Change Firewall mode of appliance in deployment page to Statefull + SNAT")
        self.configureFirewallModeUnderDeployment(self.sp1,f_mode=3)
        time.sleep(30)
        self.step.genStep("Create Address Group")
        self.configureAddressGroup(data=self.data)
        self.step.genStep("Correct Address group is set as exception filter in System Information page")
        ret_a1 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk)
        ret_a1['sfw_snat_exceptions']= 'TestAG'
        post_rest = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk, ret_a1)
        time.sleep(120)
        assert_true(self.verifyPortProtocolOnAppliance(ag='TestAG'))
        self.step.genStep("Send Traffic from TGA eth1 to TGB eth1 interface")
        self.sendTraffic(self.tgs[0],self.tb_params['WANEM-ETH1'])
        self.step.genStep(
            "verify traffic is passed from an IP not in the address group => SNAT exceptions are not applied")
        self.verifyFlowbeforedelAG()
        self.step.genStep("delete Address group")
        self.deleteAddressGroup(name=self.data["name"])
        time.sleep(120)
        assert_false(self.verifyPortProtocolOnAppliance(ag='TestAG'))
        self.verifyFlowafterdelAG()

    def verifyFlowbeforedelAG(self):
        self.step.genStep("Verify NAT info")
        for i in range(10):
            details_all = self.getFlowDetailRest(self.tb_params['TGA-ETH1'], self.tb_params['WANEM-ETH1'], '0', self.sp1)
            details = details_all['NAT']["WAN SNAT"]
            if 'No NAT Information' in details:
                if ((details['No NAT Information'] == '') and (details['Stateful-SNAT-Exception'] == 'Yes')):
                    assert_true(True,"SANT exception is applied to the flow.")
                    return True
            self.step.genStep("Reset flows in appliances")
            self.spsession.execute("active-flows reset-all")
            time.sleep(60)
        else:
            assert_true(False,"SANT is applied to the flow.")
            return False

    def verifyFlowafterdelAG(self):
        self.step.genStep("Verify NAT info")
        self.spsession.execute("en")
        for i in range(20):
            self.step.genStep("Reset flows in appliances")
            self.spsession.execute("active-flows reset-all")
            time.sleep(20)
            self.spsession.execute("active-flows reset-all")
            time.sleep(20)
            details_all = self.getFlowDetailRest(self.tb_params['TGA-ETH1'], self.tb_params['WANEM-ETH1'], '0', self.sp1)
            self.step.genInfo("Verify SNAT exception is not applicable")
            details = details_all['NAT'][self.tab]
            if 'NAT type' in details:
                assert_true(details['Stateful-SNAT-Exception'] == 'No', "SNAT exception is applied")
                assert_true(details['NAT type'] == 'source-nat','NAT Type is incorrect')
                assert_true(details['Original IP'] == self.tb_params['TGA-ETH1'], 'Original IP is not TG source IP')
                assert_true(details['NAT IP'] == self.tb_params['ECVA-WAN0'], 'NAT IP is not app WAN IP')
                break
        else:
            assert_true(False,"SNAT is not applied to the flow.")
    def verifyPortProtocolOnAppliance(self, ag, loops=10):
        applianceCliToShell(self.spsession)
        foundflag = 0
        for i in range(loops):
            cmd_cd = "grep '%s' /var/opt/tms/addressGroups/addressgroup_data" % self.data['name'].lower()
            response = self.spsession.execute(cmd_cd)
            lines = response.split("\r\n")
            lines_count = len(lines)
            for j in range(lines_count):
                row = lines[j].strip().split("|")
                try:
                    if ag.lower() in row[1].split(','):
                        return True
                except IndexError:
                    time.sleep(5)
        else:
            return False

    def tearDown(self):
        try:
            self.step.genStep("TearDown started")
            self.spsession.execute("en")
            self.spsession.execute("no cli session paging enable")
            self.spsession.execute("no route-map map1 10")
            self.spsession.execute("write mem")
            self.step.genStep("Abort traffic in tg's")
            self.abortTraffic(self.tgs[0])
            self.abortTraffic(self.tgs[1])

            self.step.genStep("Reset flows in appliances")
            self.spsession.execute("active-flows reset-all")

            self.step.genStep("Remove Stateful-SNAT exceptions filter")
            ret_a2 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk)
            ret_a2['sfw_snat_exceptions'] = ''
            post_rest = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk, ret_a2)
            time.sleep(30)
            self.step.genStep("delete Address group")
            self.deleteAllAddressGroup()
            time.sleep(30)
            self.spsession.close()
            #logger.info("closing sp session done")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass