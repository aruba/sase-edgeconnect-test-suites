import lab_credentials
from retry import retry
import logging
from api.cli.configurationcli import *
logger = logging.getLogger(__name__)
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

class SystemVxoaFlowResetTemp(SystemVxoaTemp):
    """
    DHCPv6 Client on WAN interface and Other IPv6 methods
    Author: jkumar
    """

    def init(self):
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.step = StepGenerator(self.__class__.__doc__)
        self.gmsrest = GmsRest()
        #self.sps_name = ['keerthik-ecva','keerthik-ecvb']
        self.sps = ApMgmGlobals.getallAppliance()[:2]
        #self.sps = map(lambda x: ApMgmGlobals.getApplianceByIndex(x), self.sps_name)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.nepk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        self.flow_count = 1
        self.flow_index = 0
        self.rest = GmsRest()
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.all_zones = self.drive_data['all_zones']
        self.all_segments = self.drive_data['all_segments']
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.all_wan_labels = self.drive_data['all_wan_labels']
        self.base_vrfs = ["Default", "Default", "Default", "Default", "Default", "Default", "Default", "Default",
                          "Default", "Default"]
        self.base_zones = ["Default", "Default", "Default", "Default", "Default", "Default", "Default", "Default",
                           "Default", "Default"]
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": ["1"], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                             "localBreakout": {"primary": [], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

    def create_zones(self):
        self.nextId_data = {
            "nextId": 1
        }
        postGmsRestSession(GmsRestURL.ZONES_NEXT_ID, self.nextId_data)
        zone_data = {
            "1": {"name": "red"},
            "2": {"name": "blue"}
        }
        postGmsRestSession(GmsRestURL.ZONES, zone_data)
        time.sleep(90)

    def remove_zones(self):
        zone_data = {}
        postGmsRestSession(GmsRestURL.ZONES, zone_data)
        # self.nextId_data = {
        #     "nextId": 1
        # }
        # postGmsRestSession(GmsRestURL.ZONES_NEXT_ID, self.nextId_data)
        time.sleep(60)

    @retry(Exception, delay=15, tries=10)
    def get_flow(self, netpk=None, src=None, dst=None, protocol=None,uptime="last5m"):
        try:
            self.url = "flow?nePk=" + netpk + "&&ip1=" + src + "&&&ip2=" + dst + "&ipEitherFlag=true&portEitherFlag=true&&&&&&protocol=" + protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
            logger.info(self.url)
            self.af1 = getGmsRestSession(self.url)
            logger.info(self.af1)
            if len(self.af1["flows"]) >= 1:
                for i in self.af1["flows"]:
                    if dst in i:
                        id = i[0]
                        seq = i[1]
                        # logger.info(id, seq)
                        return id, seq
            else:
                logger.info("Flow not found")
                raise AssertionError
        except AssertionError as error:
            logger.info(error)
            raise
        except Exception as error:
            logger.info(error)
            raise


    def verify_flow_reset(self, id=None, seq=None, netpk=None):
        self.getflowurl = "flow/flowDetails2?nePk=" + netpk + "&id=" + str(id) + "&seq=" + str(seq)
        flow_detail = getGmsRestSession(self.getflowurl)
        logger.info(flow_detail)
        assert_equal(flow_detail[0]["General"]["Stats"][14]["Active"], "No")

        self.flow_up_time = flow_detail[0]["General"]["Stats"][12]["Flow Up Time"]
        self.step.genInfo("denied flow up time %s" % self.flow_up_time)
        self.step.genInfo("waited for more than approx 60 sec and verify flow up time is not increased")
        time.sleep(10)
        flow_detail_1 = getGmsRestSession(self.getflowurl)
        self.step.genInfo("denied flow up time %s" % flow_detail_1[0]["General"]["Stats"][12]["Flow Up Time"])
        assert_equal(self.flow_up_time, flow_detail_1[0]["General"]["Stats"][12]["Flow Up Time"])

    def config_to_allow_inter_zone_traffic(self,sp=None):
        if sp == None:
            sp = self.sps[0]
        secmaps = {
            "data": {
                "map1": {
                    "0_1": {
                        "prio": {
                            "65535": {
                                "comment": "",
                                "gms_marked": False,
                                "match": {
                                    "acl": ""
                                },
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": "0"
                                },
                                "set": {
                                    "action": "allow"
                                }
                            }
                        }
                    },
                    "1_0": {
                        "prio": {
                            "65535": {
                                "comment": "",
                                "gms_marked": False,
                                "match": {
                                    "acl": ""
                                },
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": "0"
                                },
                                "set": {
                                    "action": "allow"
                                }
                            }
                        }
                    }
                }
            }
        }
        appliancePostBySp(RestURL.SECURITY_MAPS, secmaps, sp)

    def zones_eedisable(self):
        data = {"enable": False}
        postGmsRestSession(GmsRestURL.ZONES_EE_ENABLE, data)
        time.sleep(20)

    def zones_eeenable(self):
        data = {"enable": True}
        postGmsRestSession(GmsRestURL.ZONES_EE_ENABLE, data)
        time.sleep(20)

    def configureSecpol(self,secmaps=None,logging_priority="6",sp=None,ip=(lab_credentials.get('ip_0385')),action="deny"):
        if sp == None:
            sp = self.sps[0]
        self.step.genInfo("configure sec pol to %s from %s" % (action,ip))
        if secmaps == None:
            secmaps = {
            "data": {
              "map1": {
                "0_0": {
                  "prio": {
                    "10": {
                      "comment": "",
                      "gms_marked": False,
                      "match": {
                        "acl": "",
                        "either_ip": ip+"/32"
                      },
                      "misc": {
                        "rule": "enable",
                        "logging_priority": logging_priority,
                        "logging": "enable"
                      },
                      "set": {
                        "action": action
                      }
                    },
                    "65535": {
                      "comment": "",
                      "gms_marked": False,
                      "match": {
                        "acl": ""
                      },
                      "misc": {
                        "rule": "enable",
                        "logging": "disable",
                        "logging_priority": "0"
                      },
                      "set": {
                        "action": "allow"
                      }
                    }
                  }
                }
              }
            }
        }
        appliancePostBySp(RestURL.SECURITY_MAPS, secmaps, sp)


    def removeSecpolrule(self,secmaps=None,sp=None):
        if sp==None:
            sp=self.sps[0]
        self.step.genInfo("remove sec pol")
        applianceRestDeleteBySp("securityMaps/map1/0_0/10", sp)

    def change_overlay_order(self):
        self.step.genInfo("change overlay order")
        data = {
            "1": 2,
            "2": 1
        }
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_PRIORITY, data)

