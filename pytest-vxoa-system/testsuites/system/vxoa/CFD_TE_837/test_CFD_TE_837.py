import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp

pytestmark = [
    pytest.mark.test_CFD_TE_837
]
class test_CFD_TE_837(SystemHAVXOAOverlayNewTemp, TestCase):
    """
    VXOA: Verifying HA Peer information (GMS-18845)
    author: Natasha
    """
    def init(self):
        #sps= ApMgmGlobals.getallAppliance()
        sps = [ApMgmGlobals.getApplianceByIndex('a'),ApMgmGlobals.getApplianceByIndex('b'), ApMgmGlobals.getApplianceByIndex('c'),ApMgmGlobals.getApplianceByIndex('d')]
        ids = []
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        #mgmt_ips = [sps[0]['mgmt_addr'], sps[1]['mgmt_addr'],sps[2]['mgmt_addr'],sps[3]['mgmt_addr']]
        for sp in sps:
            mgmt_ip = sp['mgmt_addr']
            for app in appliances:
                if mgmt_ip == app['IP']:
                    ids.append(app['id'])
                    break
        nepk_list = ids
        self.step.genStep("Appliance Nepk ids are %s"%nepk_list)

        self.nepk_list = nepk_list
        
        self.deleteHAgroup()


    def test_CFD_TE_837(self):
        app_details = getGmsRestSession('appliance?nePk=%s' % self.nepk_list[0])
        self.step.genInfo("Get appliance details for appliance A: %s" % self.nepk_list[0])
        assert_false('haPeer' in app_details, "HA Peer Info found in appliance details")


        self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1])
        time.sleep(60)
        app_details = getGmsRestSession('appliance?nePk=%s' % self.nepk_list[0])
        self.step.genInfo("HA Peer Info for appliance 1: %s" % self.nepk_list[0])
        assert_true('haPeer' in app_details, "HA Peer Info not found in appliance details")
        assert_true(app_details['haPeer']['nePk'] == self.nepk_list[1], "HA Peer ID does not match")
        assert_true(app_details['haPeer']['group'] == "0", "HA Peer Group is incorrect")
        assert_true(app_details['haPeer'] ['deviceStatus']== "")

        self.deleteHAgroup()
        time.sleep(60)

        app_details = getGmsRestSession('appliance?nePk=%s' % self.nepk_list[0])
        self.step.genInfo("Get appliance details for appliance A: %s" % self.nepk_list[0])
        assert_false('haPeer' in app_details, "HA Peer Info found in appliance details")


    def tearDown(self):
        self.deleteHAgroup()