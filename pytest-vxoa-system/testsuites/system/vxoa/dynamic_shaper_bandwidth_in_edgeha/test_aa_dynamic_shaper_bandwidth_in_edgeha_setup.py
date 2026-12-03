import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_dynamic_shaper_bandwidth_temp import SystemVXOADynamicShaperBandwidthTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_dynamic_shaper_bandwidth_in_edgeha,
    pytest.mark.test_aa_dynamic_shaper_bandwidth_in_edgeha_setup
]
class TestAaDynamicShaperBandwidthInEdgehaSetup(SystemVXOADynamicShaperBandwidthTemp, TestCase):
    """
    VXOA-60129: test_aa_dynamic_shaper_bandwidth_in_edgeha_setup
    1. Configure the testbed for the HA setup
    2. Enable VRF
    3. Configure VRRP on LAN
    4. Create Overlay
    5. Create template group and Edit dynamic shaper in shaper template
    6. Apply the template group to appliances, Check for shaper configurations
    Feature Covered: Shaper , HA , VRF , VRRP , Dynamic Shaper
    author: Bharath.g-m
    """
    def init(self):
        pass

    def test_aa_dynamic_shaper_bandwidth_in_edgeha_setup(self):
        self.step.genStep("Remove old overlay")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.step.genStep('Configure label, firewal mode for appliance interfaces')
        self.update_deployment_profile(sp=self.sps[0], all_update=False, label_update=True, fwmode_update=True,
                                       labels=self.app1_labels, fwmodes=self.app1_fwmodes,
                                       interfaces=self.app1_interfaces, zones=self.app1_zones)
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True, fwmode_update=True,
                                       labels=self.app2_labels, fwmodes=self.app2_fwmodes,
                                       interfaces=self.app2_interfaces, zones=self.app2_zones)
        self.update_deployment_profile(sp=self.sps[2], all_update=False, label_update=True, fwmode_update=True,
                                       labels=self.app3_labels, fwmodes=self.app3_fwmodes,
                                       interfaces=self.app3_interfaces, zones=self.app3_zones)
        # self.startOverlayManager() By default tunnels are created using IPsec UPD
        self.step.genInfo('Configure 12030 IPsec UPD port for appliance-A')
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[0],
                           {"overlaySettings": {"ipsecUdpPort": "12030"}})
        self.step.genInfo('Configure 12050 IPsec UPD port for appliance-B')
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[1],
                           {"overlaySettings": {"ipsecUdpPort": "12050"}})
        self.step.genInfo('Configure 12040 IPsec UPD port for appliance-C')
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[2],
                           {"overlaySettings": {"ipsecUdpPort": "12040"}})
        self.step.genStep('Configure HA')
        json_data = '''{
                          "0": {
                            "appliances": [
                              {
                                "nePk": "%s",
                                "haIf": "%s",
                                "haSyncInfo": {
                                  "haSyncInterface": "%s",
                                  "localIP": "%s",
                                  "peerIP": "%s"
                                }
                              },
                              {
                                "nePk": "%s",
                                "haIf": "%s",
                                "haSyncInfo": {
                                  "haSyncInterface": "%s",
                                  "localIP": "%s",
                                  "peerIP": "%s"
                                }
                              }
                            ],
                            "subnet": "%s",
                            "mask": %s,
                            "vlanStart": %s
                                }
                        }''' % (self.nepks[0], self.ha_link, self.haSyncInterface, self.ha_localIP,
                                    self.ha_peerIP, self.nepks[1], self.ha_link, self.haSyncInterface,
                                    self.ha_peerIP, self.ha_localIP, self.ha_subnet, self.ha_mask, self.ha_vlanStart)
        json_data = json.loads(json_data)
        self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1], HAdetail=json_data)
        if compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0441'))):
            json_data = '''["%s","%s"]''' % (self.nepks[0], self.nepks[1])
            json_data = json.loads(json_data)
            postGmsRestSession(GmsRestURL.CLUSTER_INIT_EDGEHA, json_data)
        time.sleep(60)
        
        rest_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        rest_data["overwriteExistingTunnels"] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, rest_data)
        time.sleep(10)
        
        self.step.genStep("Change Overlay Manager Settings tunnel to ipsec udp")
        data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        for i, info in enumerate(data["settings"]):
            data["settings"][info]["mode"] = "ipsec_udp"
        res = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, data)
        self.step.genInfo("Overlay Manager Settings tunnel to ipsec udp: %s" % res)

        self.step.genStep('Configure VRRP priority')
        self.restoreVRRPPriority()
        self.add_segments()
        time.sleep(120)
        self.enableSubnetSharing_vrf(self.sps)
        time.sleep(60)
        self.createOverlay()
        time.sleep(60)
        self.step.genStep('Configure the deployment for the shaper details')
        json_data = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK % self.nepks[0])
        json_data["sysConfig"]["maxBW"] = self.out_shaper
        json_data["sysConfig"]["maxInBW"] = self.in_shaper
        json_data["sysConfig"]["maxInBWEnabled"] = True
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepks[0], json_data)
        json_data = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK % self.nepks[1])
        json_data["sysConfig"]["maxBW"] = self.out_shaper
        json_data["sysConfig"]["maxInBW"] = self.in_shaper
        json_data["sysConfig"]["maxInBWEnabled"] = True
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepks[1], json_data)

        try:
            deleteGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % self.template)
            time.sleep(20)
        except Exception as e:
            logger.info("Continue ...")
        self.step.genStep('Create a template')
        json_data = '''{
          "name": "%s",
          "templates": [
            {
              "name": "",
              "valObject": "object"
            }
          ]
        }''' % (self.template)
        json_data = json.loads(json_data)
        postGmsRestSession(GmsRestURL.TEMPLATE_CREATE, json_data)

        self.step.genStep('Add shaper template in newly created template')
        postGmsRestSession(GmsRestURL.TEMPLATE_SELECTION_TEMPLATEGROUPS % self.template, ["shaper"])

        self.step.genStep('Enable the dynamic shaper for Inbound and Outbound in shaper template')
        json_data = '''{
          "name": "%s",
          "templates": [
            {
              "name": "shaper",
              "valObject": {
                "inbound": {
                  "isDRCEnabled": false,
                  "wan": {
                    "traffic-class": {
                      "1": {
                        "priority": 1,
                        "min_bw": 25,
                        "max_wait": 250,
                        "excess": 10,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "RealTime",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "2": {
                        "priority": 2,
                        "min_bw": 25,
                        "max_wait": 500,
                        "excess": 10,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "CriticalApps",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "3": {
                        "priority": 3,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 10,
                        "max_bw": 80,
                        "flow_limit": 0,
                        "name": "BulkApps",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "4": {
                        "priority": 4,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 10,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "Default",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "5": {
                        "priority": 5,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 1,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "UNUSED5",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "6": {
                        "priority": 6,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 1,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "UNUSED6",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "7": {
                        "priority": 7,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 1,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "UNUSED7",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "8": {
                        "priority": 8,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 1,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "UNUSED8",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "9": {
                        "priority": 9,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 1,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "UNUSED9",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "10": {
                        "priority": 10,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 1,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "UNUSED10",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      }
                    },
                    "accuracy": 5000,
                    "enable": true,
                    "dyn_bw_enable": true
                  }
                },
                "outbound": {
                  "wan": {
                    "traffic-class": {
                      "1": {
                        "priority": 1,
                        "min_bw": 25,
                        "max_wait": 250,
                        "excess": 10,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "RealTime",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "2": {
                        "priority": 2,
                        "min_bw": 25,
                        "max_wait": 500,
                        "excess": 10,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "CriticalApps",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "3": {
                        "priority": 3,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 10,
                        "max_bw": 80,
                        "flow_limit": 0,
                        "name": "BulkApps",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "4": {
                        "priority": 4,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 10,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "Default",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "5": {
                        "priority": 5,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 1,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "UNUSED5",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "6": {
                        "priority": 6,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 1,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "UNUSED6",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "7": {
                        "priority": 7,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 1,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "UNUSED7",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "8": {
                        "priority": 8,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 1,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "UNUSED8",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "9": {
                        "priority": 9,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 1,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "UNUSED9",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      },
                      "10": {
                        "priority": 10,
                        "min_bw": 0,
                        "max_wait": 500,
                        "excess": 1,
                        "max_bw": 100,
                        "flow_limit": 0,
                        "name": "UNUSED10",
                        "min_bw_abs": 0,
                        "max_bw_abs": 10000000
                      }
                    },
                    "accuracy": 5000,
                    "enable": true,
                    "dyn_bw_enable": true
                  }
                }
              }
            }
          ]
        }''' % (self.template)
        json_data = json.loads(json_data)
        postGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % self.template, json_data)

        self.step.genStep('Apply the newly created template for appliacnces')
        json_data='''{
          "templateIds": [
            "%s"
          ]
        }''' % (self.template)
        json_data = json.loads(json_data)
        postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % self.nepks[0], json_data)
        postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % self.nepks[1], json_data)
        postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % self.nepks[2], json_data)
        time.sleep(60)

        self.checkHAStatus(self.spsessions[0])
        self.checkHAStatus(self.spsessions[1])
        self.checkShaper(self.spsessions[0], conf_rate=self.out_shaper, dyn_rate=self.out_shaper)
        self.checkShaper(self.spsessions[0], conf_rate=self.in_shaper, dyn_rate=self.in_shaper, direction="inbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.out_shaper, dyn_rate=self.out_shaper, direction="outbound")
        self.checkShaper(self.spsessions[1], conf_rate=self.in_shaper, dyn_rate=self.in_shaper, direction="inbound")


