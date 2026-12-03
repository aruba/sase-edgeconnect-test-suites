import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_tc15_Verification_With_Zones_Configured
]
class TestVerificationWithZonesConfigured(GmsAzureTemp,RestURL,unittest.TestCase):
        """
        VXOA-56464: Test case 2 verifications with Zones configured with security policies
        author: srajappa
        """
        #
        def test_configure_zone(self):
            self.gmsrest = GmsRest()
            self.zones=["Alarm"]
            self.default_zone="0"
            self.step.genStep("Enable subnet sharing and add local subnets.")
            self.__enableSubnetSharingAndAddLocal()
            self.step.genStep("Add zones: %s." % self.zones)
            self.__addZones(self.zones)
            zones_rest = getGmsRestSession(GmsRestURL.ZONES)
            #logger.info(zones_rest)
            self.zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.zones[0]})])
            self._add_zone_in_bio(self.zoneid)
            self.vmip = self.getAzureVmInterfaceIp()
            self.step.genStep("Add zones: lan and wan to alarm")
            self._add_Lan_WAN_Zone(self.zoneid,self.zoneid)
            time.sleep(30)
            self.step.genStep("verify ping to workload access")
            #self.assertTrue(GmsAzureTemp.VerifyPing(self.tgs2[0]['tgsess'], self.vmip)) # default alarm zone will have denay all
            self.assertFalse(self.VerifyPing(self.tgs2[0]['tgsess'], self.vmip))
            time.sleep(30)
            self.step.genStep("Add zones: lan to alarm and wan to default and verify ping fails")
            self._add_Lan_WAN_Zone(self.zoneid,self.default_zone)
            self.assertFalse(self.VerifyPing(self.tgs2[0]['tgsess'], self.vmip))
            #self.assertTrue(GmsAzureTemp.VerifyPing(self.tgs2[0]['tgsess'], self.vmip)) #zone conif for breakout trafffic is for lan
            time.sleep(30)
            self.step.genStep("Add security policies for each appliance with the acls configured.")
            self._addSecurityPolicies()
            self.step.genStep("verify ping to workload access")
            self.assertTrue(self.VerifyPing(self.tgs2[0]['tgsess'], self.vmip))
            self.step.genStep("Add zones: lan and wan to default")
            self._add_Lan_WAN_Zone(self.default_zone,self.default_zone)
            self._deleteSecurityPolicies()

        def __addZones(self, zones):
            zones_dict = {}
            for i, zone in enumerate(zones):
                zones_dict[str(i+1)] = {'name': zone}
            postGmsRestSession(GmsRestURL.ZONES, zones_dict)

        def __enableSubnetSharingAndAddLocal(self):
            subents = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}}
            list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subents, x), self.sps))

        def _add_Lan_WAN_Zone(self,lan,wan):
            for sp in self.sps:
                self.output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
                #logger.info(self.output)
                if self.output["modeIfs"][0]["ifName"]=="lan0" and self.output["modeIfs"][1]["ifName"]=="wan0":
                   self.output["modeIfs"][0]["applianceIPs"][0]["zone"]=lan
                   self.output["modeIfs"][1]["applianceIPs"][0]["zone"]=wan
                   self.output = appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=self.output, sp=sp)
                   #logger.info(self.output)

                else:
                    return False

        def _add_zone_in_bio(self,zone_id):
            overlay_id= self.get_overlay_id(self.overlay)
            self.bio = getGmsRestSession(GmsRestURL.OVERLAYS_CONFIG_WITH_ID %overlay_id)
            #self.bio[0]['zoneId']=zone_id
            self.gmsrest.updateOverlay(overlay_id, data={"zoneId": zone_id})
            #putGmsRestSession(GmsRestURL.OVERLAYS_CONFIG_WITH_ID %overlay_id, self.bio)

        def _addSecurityPolicies(self):
            self.data={"data":
                    {"map1":
                         {"0_1":
                              {"prio":
                                   {"10": {"match": {"acl": ""},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "1_0":
                              {"prio":
                                   {"10": {"match": {"acl": ""},
                                           "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                              "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}}}},
                    "options": {"merge": False, "templateApply": False}}
            for sp in self.sps:
                self.output = appliancePostBySp(tail_url=RestURL.SECURITY_MAPS, data=self.data, sp=sp)
                #logger.info(self.output)

        def _deleteSecurityPolicies(self):
            policy=["0_1","1_0"]
            for i in policy:
                for sp in self.sps:
                    applianceRestDeleteBySp(tail_url=RestURL.SECURITY_MAPS+"/map1/"+i, sp=sp)

        def tearDown(self):
            self._deleteSecurityPolicies()
            self._add_zone_in_bio(0)




