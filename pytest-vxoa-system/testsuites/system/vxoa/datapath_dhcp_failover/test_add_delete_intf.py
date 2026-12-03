import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.test_add_delete_intf
]
class TestAddDeleteIntf(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    Setup for DHCP Failover Test Cases.

    author: yizhang
    """
    def init(self):
        self.enable_auto_subnet_sharing(self.spsessions)
        self.vrf_init()
        self.enable_vrf()
        self.zones = ["BGNET", "GUEST"]
        self.all_segments = ["BGNET", "GUEST"]
        self.add_segments(self.all_segments)
        self.enableSubnetSharing_vrf(sps=self.sps)
        self.delete_zones()
        self.add_zones(zones=self.zones)
        pass

    def enable_auto_subnet_sharing(self,sps):
        for spsession in sps:
            self.step.genInfo("enabling auto subnet sharing of local lan and wan interfaces")
            spsession.execute('system auto-subnet add-local-lan enable')
            spsession.execute('system auto-subnet add-local-wan enable')
            time.sleep(2)

    def setupHAWithDHCP(self):
        self.step.genStep("Setup HA with DHCP Server between appliances.")
        ecva_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True, "haIf": "lan1",
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "",
                                      "ecTierBW": 0}}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1608')), "mask": "24",
                                                                         "subif": None, "wanNexthop": "",
                                                                         "wanSide": False, "lanSide": True,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "", "maxBW": {},
                                                                         "zone": 0, "comment": "", "version": 4,
                                                                         "dhcpd": {"type": "server", "server": {
                                                                             "prefix": (lab_credentials.get('ip_1606') + "/24"),
                                                                             "ipStart": (lab_credentials.get('ip_1610')),
                                                                             "ipEnd": (lab_credentials.get('ip_1616')),
                                                                             "gw": [(lab_credentials.get('ip_1607'))], "dns": [(lab_credentials.get('ip_0385'))],
                                                                             "ntpd": [], "netbios": [],
                                                                             "netbiosNodeType": "B", "maxLease": 3600,
                                                                             "defaultLease": 3600, "options": {},
                                                                             "host": {}, "failover": False},
                                                                                   "relay": {"dhcpserver": [],
                                                                                             "option82": False,
                                                                                             "option82_policy": "append"}}}]},
                                                                   {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1605')), "mask": "24",
                                                                         "subif": None, "wanNexthop": (lab_credentials.get('ip_1604')),
                                                                         "wanSide": True, "lanSide": False,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "1",
                                                                         "maxBW": {"outbound": "4000"}, "zone": 0,
                                                                         "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr3", "ifName": "lan1",
                                                                    "applianceIPs": [{"ip": (lab_credentials.get('ip_2854')), "mask": 30,
                                                                                      "wanNexthop": (lab_credentials.get('ip_2855')),
                                                                                      "dhcp": False, "lanSide": False,
                                                                                      "wanSide": True, "label": "2",
                                                                                      "harden": 0, "behindNAT": "none",
                                                                                      "maxBW": {"outbound": "4000"},
                                                                                      "haif": True, "zone": 0,
                                                                                      "vlan": 100}], "side": "wan"},
                                                                   {"devNum": "rtr4", "ifName": "lan1",
                                                                    "applianceIPs": [{"ip": (lab_credentials.get('ip_2858')), "mask": 30,
                                                                                      "wanNexthop": "", "dhcp": False,
                                                                                      "lanSide": True, "wanSide": False,
                                                                                      "label": "", "harden": 0,
                                                                                      "behindNAT": "none", "maxBW": {},
                                                                                      "haif": True, "zone": 0,
                                                                                      "vlan": 101}], "side": "lan"}],
            "dpRoutes": [], "dhcpFailover": {}}
        ecvc_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True, "haIf": "lan1",
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "",
                                      "ecTierBW": 0}}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1609')), "mask": "24",
                                                                         "subif": None, "wanNexthop": "",
                                                                         "wanSide": False, "lanSide": True,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "", "maxBW": {},
                                                                         "zone": 0, "comment": "", "version": 4,
                                                                         "dhcpd": {"type": "server", "server": {
                                                                             "prefix": (lab_credentials.get('ip_1606') + "/24"),
                                                                             "ipStart": (lab_credentials.get('ip_1610')),
                                                                             "ipEnd": (lab_credentials.get('ip_1616')),
                                                                             "gw": [(lab_credentials.get('ip_1607'))], "dns": [(lab_credentials.get('ip_0385'))],
                                                                             "ntpd": [], "netbios": [],
                                                                             "netbiosNodeType": "B", "maxLease": 3600,
                                                                             "defaultLease": 3600, "options": {},
                                                                             "host": {}, "failover": False},
                                                                                   "relay": {"dhcpserver": [],
                                                                                             "option82": False,
                                                                                             "option82_policy": "append"}}}]},
                                                                   {"devNum": "rtr3", "ifName": "wan0", "ifSide": "wan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1623')), "mask": "24",
                                                                         "subif": None, "wanNexthop": (lab_credentials.get('ip_1622')),
                                                                         "wanSide": True, "lanSide": False,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "2",
                                                                         "maxBW": {"outbound": "4000"}, "zone": 0,
                                                                         "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr2", "ifName": "lan1",
                                                                    "applianceIPs": [{"ip": (lab_credentials.get('ip_2855')), "mask": 30,
                                                                                      "wanNexthop": "", "dhcp": False,
                                                                                      "lanSide": True, "wanSide": False,
                                                                                      "label": "", "harden": 0,
                                                                                      "behindNAT": "none", "maxBW": {},
                                                                                      "haif": True, "zone": 0,
                                                                                      "vlan": 100}], "side": "lan"},
                                                                   {"devNum": "rtr4", "ifName": "lan1",
                                                                    "applianceIPs": [{"ip": (lab_credentials.get('ip_2857')), "mask": 30,
                                                                                      "wanNexthop": (lab_credentials.get('ip_2858')),
                                                                                      "dhcp": False, "lanSide": False,
                                                                                      "wanSide": True, "label": "1",
                                                                                      "harden": 0, "behindNAT": "none",
                                                                                      "maxBW": {"outbound": "4000"},
                                                                                      "haif": True, "zone": 0,
                                                                                      "vlan": 101}], "side": "wan"}],
            "dpRoutes": [], "dhcpFailover": {}}
        # ha_data = {"0": {"appliances": [{"nePk": self.ecva_ne, "haIf": "lan1"}, {"nePk": self.ecvc_ne, "haIf": "lan1"}],
        #                  "subnet": self.ha_subnet,"mask": 30,
        #                     "vlanStart": 100}}
        ha_data = {
            "0": {
                "appliances": [
                    {
                        "nePk": self.ecva_ne,
                        "haIf": "lan1",
                        "haSyncInfo": {
                            "haSyncInterface": "lan1.164",
                            "localIP": (lab_credentials.get('ip_2867')),
                            "peerIP": (lab_credentials.get('ip_2866')),
                            "vlanMask": 0
                        }
                    },
                    {
                        "nePk": self.ecvc_ne,
                        "haIf": "lan1",
                        "haSyncInfo": {
                            "haSyncInterface": "lan1.164",
                            "localIP": (lab_credentials.get('ip_2866')),
                            "peerIP": (lab_credentials.get('ip_2867')),
                            "vlanMask": 0
                        }
                    }
                ],
                "subnet": (lab_credentials.get('ip_2853') + "/24"),
                "mask": 30,
                "vlanStart": 100
            }
        }
        for i in range(10):
            try:
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecva_ne, ecva_deployment)
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecvc_ne, ecvc_deployment)
                postGmsRestSession(GmsRestURL.HAGROUPS, ha_data)
                break
            except Exception as e:
                self.step.genStep("Failed to apply HA deployment: %s." % e)
                self.step.genStep("Sleep 30 seconds and try again.")
                time.sleep(30)
        if i == 9:
            raise Exception("Failed to apply HA deployment.")
        self.step.genStep("Update different IPSec UDP Ports for appliances.")
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.ecva_ne,
                           {"overlaySettings": {"ipsecUdpPort": "13010", "isUserDefinedIPSecUDPPort": True},
                            "contact": {"name": "", "email": ""},
                            "location": {"address": "", "address2": "", "city": "", "country": "", "state": "",
                                         "zipCode": ""}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.ecvc_ne,
                           {"overlaySettings": {"ipsecUdpPort": "13000", "isUserDefinedIPSecUDPPort": True},
                            "contact": {"name": "", "email": ""},
                            "location": {"address": "", "address2": "", "city": "", "country": "", "state": "",
                                         "zipCode": ""}})
        self.step.genStep("Enable overlay manager.")
        overlay_json = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        overlay_json['enable']=True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_json)


    def add_interface(self):
        self.step.genStep("Add interface with DHCP Failover enabled without My_IP and Peer_IP")
        ecva_deployment = {
            "sysConfig": {
                    "mode": "router",
                    "useMgmt0": False,
                    "tenG": False,
                    "bonding": True,
                    "maxBW": 4000,
                    "propagateLinkDown": False,
                    "singleBridge": False,
                    "inline": True,
                    "vrfEnable": True,
                    "serverPerSegment": False,
                    "ifLabels": {
                      "lan": [
                        {
                          "id": "4",
                          "name": "Voice"
                        },
                        {
                          "id": "5",
                          "name": "Data"
                        }
                      ],
                      "wan": [
                        {
                          "id": "1",
                          "name": "MPLS1"
                        },
                        {
                          "id": "2",
                          "name": "INET1"
                        },
                        {
                          "id": "3",
                          "name": "LTE"
                        },
                        {
                          "id": "6",
                          "name": "INET2"
                        },
                        {
                          "id": "7",
                          "name": "MPLS2"
                        }
                      ]
                    },
                    "haIf": "lan1",
                    "zones": [
                      {
                        "id": "1",
                        "name": "Default"
                      },
                      {
                        "id": "2",
                        "name": "Unknown"
                      },
                      {
                        "id": "3",
                        "name": "Default"
                      },
                      {
                        "id": "4",
                        "name": "Unknown"
                      },
                      {
                        "id": "5",
                        "name": "BGNET"
                      },
                      {
                        "id": "6",
                        "name": "GUEST"
                      },
                      {
                        "id": "7",
                        "name": "BGNET"
                      },
                      {
                        "id": "8",
                        "name": "GUEST"
                      },
                      {
                        "id": "9",
                        "name": "BGNET"
                      },
                      {
                        "id": "10",
                        "name": "GUEST"
                      }
                    ],
                    "vrfs": [
                      {
                        "id": "0",
                        "name": "Default"
                      },
                      {
                        "id": "1",
                        "name": "BGNET"
                      },
                      {
                        "id": "2",
                        "name": "GUEST"
                      }
                    ],
                    "vrfZonesMap": {
                      "0": {
                        "0": {
                          "id": 0,
                          "name": "Default"
                        },
                        "1": {
                          "id": 5,
                          "name": "BGNET"
                        },
                        "2": {
                          "id": 6,
                          "name": "GUEST"
                        }
                      },
                      "1": {
                        "0": {
                          "id": 1,
                          "name": "Default"
                        },
                        "1": {
                          "id": 7,
                          "name": "BGNET"
                        },
                        "2": {
                          "id": 8,
                          "name": "GUEST"
                        }
                      },
                      "2": {
                        "0": {
                          "id": 3,
                          "name": "Default"
                        },
                        "1": {
                          "id": 9,
                          "name": "BGNET"
                        },
                        "2": {
                          "id": 10,
                          "name": "GUEST"
                        }
                      }
                    },
                    "maxInSysBW": "200000",
                    "maxObSysBW": "4000",
                    "license": {
                      "ecMini": False,
                      "ecPlus": False,
                      "ecTier": "",
                      "ecTierBW": 0,
                      "ecBoost": False,
                      "ecBoostBW": 0,
                      "accountType": "fx",
                      "fx": {}
                    }
                  },
                  "mgmtIfData": {
                    "mgmt0": {
                      "dhcp": True,
                      "nexthop": (lab_credentials.get('ip_2242')),
                      "ip": (lab_credentials.get('ip_2248')),
                      "mask": 24
                    }
                  },
                  "modeIfs": [
                    {
                      "devNum": "rtr1",
                      "ifName": "lan0",
                      "applianceIPs": [
                        {
                          "ip": (lab_credentials.get('ip_1608')),
                          "mask": 24,
                          "wanNexthop": ("0.0.0.0"),
                          "dhcp": False,
                          "lanSide": True,
                          "wanSide": False,
                          "label": "",
                          "harden": 0,
                          "behindNAT": "none",
                          "maxBW": {},
                          "zone": 7,
                          "comment": "",
                          "vrf": 1,
                          "proxy_arp": False,
                          "vlan": 450,
                          "dhcpd": {
                            "type": "server",
                            "server": {
                              "prefix": (lab_credentials.get('ip_1606') + "/24"),
                              "ipStart": (lab_credentials.get('ip_1612')),
                              "ipEnd": (lab_credentials.get('ip_1615')),
                              "gw": [
                                (lab_credentials.get('ip_1607'))
                              ],
                              "dns": [
                                (lab_credentials.get('ip_0385'))
                              ],
                              "ntpd": [],
                              "netbios": [],
                              "netbiosNodeType": "B",
                              "maxLease": 3600,
                              "defaultLease": 3600,
                              "ip_range": {},
                              "options": {},
                              "host": {},
                              "failover": True
                            },
                            "relay": {
                              "dhcpserver": [],
                              "option82": False,
                              "option82_policy": "append"
                            }
                          }
                        },
                        {
                          "ip": (lab_credentials.get('ip_2295')),
                          "mask": 24,
                          "wanNexthop": ("0.0.0.0"),
                          "dhcp": False,
                          "lanSide": True,
                          "wanSide": False,
                          "label": "",
                          "harden": 0,
                          "behindNAT": "none",
                          "maxBW": {},
                          "zone": 10,
                          "comment": "",
                          "vrf": 2,
                          "proxy_arp": False,
                          "vlan": 400,
                          "dhcpd": {
                            "type": "server",
                            "server": {
                              "prefix": (lab_credentials.get('ip_2293') + "/24"),
                              "ipStart": (lab_credentials.get('ip_2297')),
                              "ipEnd": (lab_credentials.get('ip_2298')),
                              "gw": [
                                (lab_credentials.get('ip_2294'))
                              ],
                              "dns": [],
                              "ntpd": [],
                              "netbios": [],
                              "netbiosNodeType": "B",
                              "maxLease": 3600,
                              "defaultLease": 3600,
                              "ip_range": {},
                              "options": {},
                              "host": {},
                              "failover": True
                            },
                            "relay": {
                              "dhcpserver": [],
                              "option82": False,
                              "option82_policy": "append"
                            }
                          }
                        }
                      ]
                    },
                    {
                      "devNum": "rtr2",
                      "ifName": "wan0",
                      "applianceIPs": [
                        {
                          "ip": (lab_credentials.get('ip_1605')),
                          "mask": 24,
                          "wanNexthop": (lab_credentials.get('ip_1604')),
                          "dhcp": False,
                          "lanSide": False,
                          "wanSide": True,
                          "label": "1",
                          "harden": 0,
                          "behindNAT": "none",
                          "maxBW": {
                            "outbound": 4000
                          },
                          "zone": 0,
                          "comment": "",
                          "vrf": 0,
                          "proxy_arp": False
                        }
                      ]
                    },
                    {
                      "devNum": "rtr3",
                      "ifName": "lan1",
                      "applianceIPs": [
                        {
                          "ip": (lab_credentials.get('ip_2854')),
                          "mask": 30,
                          "wanNexthop": (lab_credentials.get('ip_2855')),
                          "dhcp": False,
                          "lanSide": False,
                          "wanSide": True,
                          "label": "2",
                          "harden": 0,
                          "behindNAT": "none",
                          "maxBW": {
                            "outbound": 4000
                          },
                          "zone": 0,
                          "comment": "",
                          "vrf": 0,
                          "proxy_arp": False,
                          "vlan": 100
                        }
                      ]
                    },
                    {
                      "devNum": "rtr4",
                      "ifName": "lan1",
                      "applianceIPs": [
                        {
                          "ip": (lab_credentials.get('ip_2858')),
                          "mask": 30,
                          "wanNexthop": ("0.0.0.0"),
                          "dhcp": False,
                          "lanSide": True,
                          "wanSide": False,
                          "label": "",
                          "harden": 0,
                          "behindNAT": "none",
                          "maxBW": {},
                          "zone": 0,
                          "comment": "",
                          "vrf": 0,
                          "proxy_arp": False,
                          "vlan": 101
                        }
                      ]
                    }
                  ],
                  "dpRoutes": [],
                  "vifs": {
                    "pppoe": [],
                    "bondedIfs": []
                  }, "dhcpFailover": {}}
        ecvc_deployment = {
            "sysConfig": {
                "mode": "router",
                "useMgmt0": False,
                "tenG": False,
                "bonding": True,
                "maxBW": 4000,
                "propagateLinkDown": False,
                "singleBridge": False,
                "inline": True,
                "vrfEnable": True,
                "serverPerSegment": False,
                "ifLabels": {
                  "lan": [
                    {
                      "id": "4",
                      "name": "Voice"
                    },
                    {
                      "id": "5",
                      "name": "Data"
                    }
                  ],
                  "wan": [
                    {
                      "id": "1",
                      "name": "MPLS1"
                    },
                    {
                      "id": "2",
                      "name": "INET1"
                    },
                    {
                      "id": "3",
                      "name": "LTE"
                    },
                    {
                      "id": "6",
                      "name": "INET2"
                    },
                    {
                      "id": "7",
                      "name": "MPLS2"
                    }
                  ]
                },
                "haIf": "lan1",
                "zones": [
                  {
                    "id": "1",
                    "name": "Default"
                  },
                  {
                    "id": "2",
                    "name": "Unknown"
                  },
                  {
                    "id": "3",
                    "name": "Default"
                  },
                  {
                    "id": "4",
                    "name": "Unknown"
                  },
                  {
                    "id": "5",
                    "name": "BGNET"
                  },
                  {
                    "id": "6",
                    "name": "GUEST"
                  },
                  {
                    "id": "7",
                    "name": "BGNET"
                  },
                  {
                    "id": "8",
                    "name": "GUEST"
                  },
                  {
                    "id": "9",
                    "name": "BGNET"
                  },
                  {
                    "id": "10",
                    "name": "GUEST"
                  }
                ],
                "vrfs": [
                  {
                    "id": "0",
                    "name": "Default"
                  },
                  {
                    "id": "1",
                    "name": "BGNET"
                  },
                  {
                    "id": "2",
                    "name": "GUEST"
                  }
                ],
                "vrfZonesMap": {
                  "0": {
                    "0": {
                      "id": 0,
                      "name": "Default"
                    },
                    "1": {
                      "id": 5,
                      "name": "BGNET"
                    },
                    "2": {
                      "id": 6,
                      "name": "GUEST"
                    }
                  },
                  "1": {
                    "0": {
                      "id": 1,
                      "name": "Default"
                    },
                    "1": {
                      "id": 7,
                      "name": "BGNET"
                    },
                    "2": {
                      "id": 8,
                      "name": "GUEST"
                    }
                  },
                  "2": {
                    "0": {
                      "id": 3,
                      "name": "Default"
                    },
                    "1": {
                      "id": 9,
                      "name": "BGNET"
                    },
                    "2": {
                      "id": 10,
                      "name": "GUEST"
                    }
                  }
                },
                "maxInSysBW": "200000",
                "maxObSysBW": "4000",
                "license": {
                  "ecMini": False,
                  "ecPlus": False,
                  "ecTier": "",
                  "ecTierBW": 0,
                  "ecBoost": False,
                  "ecBoostBW": 0,
                  "accountType": "fx",
                  "fx": {}
                }
              },
              "mgmtIfData": {
                "mgmt0": {
                  "dhcp": True,
                  "nexthop": (lab_credentials.get('ip_2242')),
                  "ip": (lab_credentials.get('ip_2249')),
                  "mask": 24
                }
              },
              "modeIfs": [
                {
                  "devNum": "rtr1",
                  "ifName": "lan0",
                  "applianceIPs": [
                    {
                      "ip": (lab_credentials.get('ip_1609')),
                      "mask": 24,
                      "wanNexthop": ("0.0.0.0"),
                      "dhcp": False,
                      "lanSide": True,
                      "wanSide": False,
                      "label": "",
                      "harden": 0,
                      "behindNAT": "none",
                      "maxBW": {},
                      "zone": 7,
                      "comment": "",
                      "vrf": 1,
                      "proxy_arp": False,
                      "vlan": 450,
                      "dhcpd": {
                        "type": "server",
                        "server": {
                          "prefix": (lab_credentials.get('ip_1606') + "/24"),
                          "ipStart": (lab_credentials.get('ip_1612')),
                          "ipEnd": (lab_credentials.get('ip_1615')),
                          "gw": [
                            (lab_credentials.get('ip_1607'))
                          ],
                          "dns": [
                            (lab_credentials.get('ip_0385'))
                          ],
                          "ntpd": [],
                          "netbios": [],
                          "netbiosNodeType": "B",
                          "maxLease": 3600,
                          "defaultLease": 3600,
                          "ip_range": {},
                          "options": {},
                          "host": {},
                          "failover": True
                        },
                        "relay": {
                          "dhcpserver": [],
                          "option82": False,
                          "option82_policy": "append"
                        }
                      }
                    },
                    {
                      "ip": (lab_credentials.get('ip_2296')),
                      "mask": 24,
                      "wanNexthop": ("0.0.0.0"),
                      "dhcp": False,
                      "lanSide": True,
                      "wanSide": False,
                      "label": "",
                      "harden": 0,
                      "behindNAT": "none",
                      "maxBW": {},
                      "zone": 10,
                      "comment": "",
                      "vrf": 2,
                      "proxy_arp": False,
                      "vlan": 400,
                      "dhcpd": {
                        "type": "server",
                        "server": {
                          "prefix": (lab_credentials.get('ip_2293') + "/24"),
                          "ipStart": (lab_credentials.get('ip_2297')),
                          "ipEnd": (lab_credentials.get('ip_2299')),
                          "gw": [
                              (lab_credentials.get('ip_2294'))
                          ],
                          "dns": [],
                          "ntpd": [],
                          "netbios": [],
                          "netbiosNodeType": "B",
                          "maxLease": 3600,
                          "defaultLease": 3600,
                          "ip_range": {},
                          "options": {},
                          "host": {},
                          "failover": True
                        },
                        "relay": {
                          "dhcpserver": [],
                          "option82": False,
                          "option82_policy": "append"
                        }
                      }
                    }
                  ]
                },
                {
                  "devNum": "rtr2",
                  "ifName": "lan1",
                  "applianceIPs": [
                    {
                      "ip": (lab_credentials.get('ip_2855')),
                      "mask": 30,
                      "wanNexthop": ("0.0.0.0"),
                      "dhcp": False,
                      "lanSide": True,
                      "wanSide": False,
                      "label": "",
                      "harden": 0,
                      "behindNAT": "none",
                      "maxBW": {},
                      "zone": 0,
                      "comment": "",
                      "vrf": 0,
                      "proxy_arp": False,
                      "vlan": 100
                    }
                  ]
                },
                {
                  "devNum": "rtr3",
                  "ifName": "wan0",
                  "applianceIPs": [
                    {
                      "ip": (lab_credentials.get('ip_1623')),
                      "mask": 24,
                      "wanNexthop": (lab_credentials.get('ip_1622')),
                      "dhcp": False,
                      "lanSide": False,
                      "wanSide": True,
                      "label": "2",
                      "harden": 0,
                      "behindNAT": "none",
                      "maxBW": {
                        "outbound": 4000
                      },
                      "zone": 0,
                      "comment": "",
                      "vrf": 0,
                      "proxy_arp": False
                    }
                  ]
                },
                {
                  "devNum": "rtr4",
                  "ifName": "lan1",
                  "applianceIPs": [
                    {
                      "ip": (lab_credentials.get('ip_2857')),
                      "mask": 30,
                      "wanNexthop": (lab_credentials.get('ip_2858')),
                      "dhcp": False,
                      "lanSide": False,
                      "wanSide": True,
                      "label": "1",
                      "harden": 0,
                      "behindNAT": "none",
                      "maxBW": {
                        "outbound": 4000
                      },
                      "zone": 0,
                      "comment": "",
                      "vrf": 0,
                      "proxy_arp": False,
                      "vlan": 101
                    }
                  ]
                }
              ],
              "dpRoutes": [],
              "vifs": {
                "pppoe": [],
                "bondedIfs": []
              }, "dhcpFailover": {}}
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecva_ne, ecva_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecvc_ne, ecvc_deployment)
        time.sleep(90)


    def delete_intf(self):
        self.step.genStep("Delete the lan interface")
        ecva_deployment = {
            "sysConfig": {
                "mode": "router",
                "useMgmt0": False,
                "tenG": False,
                "bonding": True,
                "maxBW": 4000,
                "propagateLinkDown": False,
                "singleBridge": False,
                "inline": True,
                "vrfEnable": True,
                "serverPerSegment": False,
                "ifLabels": {
                    "lan": [
                        {
                            "id": "4",
                            "name": "Voice"
                        },
                        {
                            "id": "5",
                            "name": "Data"
                        }
                    ],
                    "wan": [
                        {
                            "id": "1",
                            "name": "MPLS1"
                        },
                        {
                            "id": "2",
                            "name": "INET1"
                        },
                        {
                            "id": "3",
                            "name": "LTE"
                        },
                        {
                            "id": "6",
                            "name": "INET2"
                        },
                        {
                            "id": "7",
                            "name": "MPLS2"
                        }
                    ]
                },
                "haIf": "lan1",
                "zones": [
                    {
                        "id": "1",
                        "name": "Default"
                    },
                    {
                        "id": "2",
                        "name": "Unknown"
                    },
                    {
                        "id": "3",
                        "name": "Default"
                    },
                    {
                        "id": "4",
                        "name": "Unknown"
                    },
                    {
                        "id": "5",
                        "name": "BGNET"
                    },
                    {
                        "id": "6",
                        "name": "GUEST"
                    },
                    {
                        "id": "7",
                        "name": "BGNET"
                    },
                    {
                        "id": "8",
                        "name": "GUEST"
                    },
                    {
                        "id": "9",
                        "name": "BGNET"
                    },
                    {
                        "id": "10",
                        "name": "GUEST"
                    }
                ],
                "vrfs": [
                    {
                        "id": "0",
                        "name": "Default"
                    },
                    {
                        "id": "1",
                        "name": "BGNET"
                    },
                    {
                        "id": "2",
                        "name": "GUEST"
                    }
                ],
                "vrfZonesMap": {
                    "0": {
                        "0": {
                            "id": 0,
                            "name": "Default"
                        },
                        "1": {
                            "id": 5,
                            "name": "BGNET"
                        },
                        "2": {
                            "id": 6,
                            "name": "GUEST"
                        }
                    },
                    "1": {
                        "0": {
                            "id": 1,
                            "name": "Default"
                        },
                        "1": {
                            "id": 7,
                            "name": "BGNET"
                        },
                        "2": {
                            "id": 8,
                            "name": "GUEST"
                        }
                    },
                    "2": {
                        "0": {
                            "id": 3,
                            "name": "Default"
                        },
                        "1": {
                            "id": 9,
                            "name": "BGNET"
                        },
                        "2": {
                            "id": 10,
                            "name": "GUEST"
                        }
                    }
                },
                "maxInSysBW": "200000",
                "maxObSysBW": "4000",
                "license": {
                    "ecMini": False,
                    "ecPlus": False,
                    "ecTier": "",
                    "ecTierBW": 0,
                    "ecBoost": False,
                    "ecBoostBW": 0,
                    "accountType": "fx",
                    "fx": {}
                }
            },
            "mgmtIfData": {
                "mgmt0": {
                    "dhcp": True,
                    "nexthop": (lab_credentials.get('ip_2242')),
                    "ip": (lab_credentials.get('ip_2248')),
                    "mask": 24
                }
            },
            "modeIfs": [
                {
                    "devNum": "rtr2",
                    "ifName": "wan0",
                    "applianceIPs": [
                        {
                            "ip": (lab_credentials.get('ip_1605')),
                            "mask": 24,
                            "wanNexthop": (lab_credentials.get('ip_1604')),
                            "dhcp": False,
                            "lanSide": False,
                            "wanSide": True,
                            "label": "1",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {
                                "outbound": 4000
                            },
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False
                        }
                    ]
                },
                {
                    "devNum": "rtr3",
                    "ifName": "lan1",
                    "applianceIPs": [
                        {
                            "ip": (lab_credentials.get('ip_2854')),
                            "mask": 30,
                            "wanNexthop": (lab_credentials.get('ip_2855')),
                            "dhcp": False,
                            "lanSide": False,
                            "wanSide": True,
                            "label": "2",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {
                                "outbound": 4000
                            },
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False,
                            "vlan": 100
                        }
                    ]
                },
                {
                    "devNum": "rtr4",
                    "ifName": "lan1",
                    "applianceIPs": [
                        {
                            "ip": (lab_credentials.get('ip_2858')),
                            "mask": 30,
                            "wanNexthop": ("0.0.0.0"),
                            "dhcp": False,
                            "lanSide": True,
                            "wanSide": False,
                            "label": "",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {},
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False,
                            "vlan": 101
                        }
                    ]
                }
            ],
            "dpRoutes": [],
            "vifs": {
                "pppoe": [],
                "bondedIfs": []
            }, "dhcpFailover": {}}
        ecvc_deployment = {
            "sysConfig": {
                "mode": "router",
                "useMgmt0": False,
                "tenG": False,
                "bonding": True,
                "maxBW": 4000,
                "propagateLinkDown": False,
                "singleBridge": False,
                "inline": True,
                "vrfEnable": True,
                "serverPerSegment": False,
                "ifLabels": {
                    "lan": [
                        {
                            "id": "4",
                            "name": "Voice"
                        },
                        {
                            "id": "5",
                            "name": "Data"
                        }
                    ],
                    "wan": [
                        {
                            "id": "1",
                            "name": "MPLS1"
                        },
                        {
                            "id": "2",
                            "name": "INET1"
                        },
                        {
                            "id": "3",
                            "name": "LTE"
                        },
                        {
                            "id": "6",
                            "name": "INET2"
                        },
                        {
                            "id": "7",
                            "name": "MPLS2"
                        }
                    ]
                },
                "haIf": "lan1",
                "zones": [
                    {
                        "id": "1",
                        "name": "Default"
                    },
                    {
                        "id": "2",
                        "name": "Unknown"
                    },
                    {
                        "id": "3",
                        "name": "Default"
                    },
                    {
                        "id": "4",
                        "name": "Unknown"
                    },
                    {
                        "id": "5",
                        "name": "BGNET"
                    },
                    {
                        "id": "6",
                        "name": "GUEST"
                    },
                    {
                        "id": "7",
                        "name": "BGNET"
                    },
                    {
                        "id": "8",
                        "name": "GUEST"
                    },
                    {
                        "id": "9",
                        "name": "BGNET"
                    },
                    {
                        "id": "10",
                        "name": "GUEST"
                    }
                ],
                "vrfs": [
                    {
                        "id": "0",
                        "name": "Default"
                    },
                    {
                        "id": "1",
                        "name": "BGNET"
                    },
                    {
                        "id": "2",
                        "name": "GUEST"
                    }
                ],
                "vrfZonesMap": {
                    "0": {
                        "0": {
                            "id": 0,
                            "name": "Default"
                        },
                        "1": {
                            "id": 5,
                            "name": "BGNET"
                        },
                        "2": {
                            "id": 6,
                            "name": "GUEST"
                        }
                    },
                    "1": {
                        "0": {
                            "id": 1,
                            "name": "Default"
                        },
                        "1": {
                            "id": 7,
                            "name": "BGNET"
                        },
                        "2": {
                            "id": 8,
                            "name": "GUEST"
                        }
                    },
                    "2": {
                        "0": {
                            "id": 3,
                            "name": "Default"
                        },
                        "1": {
                            "id": 9,
                            "name": "BGNET"
                        },
                        "2": {
                            "id": 10,
                            "name": "GUEST"
                        }
                    }
                },
                "maxInSysBW": "200000",
                "maxObSysBW": "4000",
                "license": {
                    "ecMini": False,
                    "ecPlus": False,
                    "ecTier": "",
                    "ecTierBW": 0,
                    "ecBoost": False,
                    "ecBoostBW": 0,
                    "accountType": "fx",
                    "fx": {}
                }
            },
            "mgmtIfData": {
                "mgmt0": {
                    "dhcp": True,
                    "nexthop": (lab_credentials.get('ip_2242')),
                    "ip": (lab_credentials.get('ip_2249')),
                    "mask": 24
                }
            },
            "modeIfs": [
                {
                    "devNum": "rtr2",
                    "ifName": "lan1",
                    "applianceIPs": [
                        {
                            "ip": (lab_credentials.get('ip_2855')),
                            "mask": 30,
                            "wanNexthop": ("0.0.0.0"),
                            "dhcp": False,
                            "lanSide": True,
                            "wanSide": False,
                            "label": "",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {},
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False,
                            "vlan": 100
                        }
                    ]
                },
                {
                    "devNum": "rtr3",
                    "ifName": "wan0",
                    "applianceIPs": [
                        {
                            "ip": (lab_credentials.get('ip_1623')),
                            "mask": 24,
                            "wanNexthop": (lab_credentials.get('ip_1622')),
                            "dhcp": False,
                            "lanSide": False,
                            "wanSide": True,
                            "label": "2",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {
                                "outbound": 4000
                            },
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False
                        }
                    ]
                },
                {
                    "devNum": "rtr4",
                    "ifName": "lan1",
                    "applianceIPs": [
                        {
                            "ip": (lab_credentials.get('ip_2857')),
                            "mask": 30,
                            "wanNexthop": (lab_credentials.get('ip_2858')),
                            "dhcp": False,
                            "lanSide": False,
                            "wanSide": True,
                            "label": "1",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {
                                "outbound": 4000
                            },
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False,
                            "vlan": 101
                        }
                    ]
                }
            ],
            "dpRoutes": [],
            "vifs": {
                "pppoe": [],
                "bondedIfs": []
            }, "dhcpFailover": {}}
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecva_ne, ecva_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecvc_ne, ecvc_deployment)
        time.sleep(90)

    def readd_intf_with_dhcp_failover(self):
        self.step.genStep("Re-add Interface with DHCP Failover settings")
        ecva_deployment = {
            "sysConfig": {
                "mode": "router",
                "useMgmt0": False,
                "tenG": False,
                "bonding": True,
                "maxBW": 4000,
                "propagateLinkDown": False,
                "singleBridge": False,
                "inline": True,
                "vrfEnable": True,
                "serverPerSegment": True,
                "ifLabels": {
                    "lan": [
                        {
                            "id": "4",
                            "name": "Voice"
                        },
                        {
                            "id": "5",
                            "name": "Data"
                        }
                    ],
                    "wan": [
                        {
                            "id": "1",
                            "name": "MPLS1"
                        },
                        {
                            "id": "2",
                            "name": "INET1"
                        },
                        {
                            "id": "3",
                            "name": "LTE"
                        },
                        {
                            "id": "6",
                            "name": "INET2"
                        },
                        {
                            "id": "7",
                            "name": "MPLS2"
                        }
                    ]
                },
                "haIf": "lan1",
                "zones": [
                    {
                        "id": "25",
                        "name": "Default"
                    },
                    {
                        "id": "28",
                        "name": "Unknown"
                    },
                    {
                        "id": "29",
                        "name": "Default"
                    },
                    {
                        "id": "32",
                        "name": "Unknown"
                    },
                    {
                        "id": "33",
                        "name": "BGNET"
                    },
                    {
                        "id": "34",
                        "name": "GUEST"
                    },
                    {
                        "id": "35",
                        "name": "BGNET"
                    },
                    {
                        "id": "36",
                        "name": "GUEST"
                    },
                    {
                        "id": "37",
                        "name": "BGNET"
                    },
                    {
                        "id": "38",
                        "name": "GUEST"
                    }
                ],
                "vrfs": [
                    {
                        "id": "0",
                        "name": "Default"
                    },
                    {
                        "id": "5",
                        "name": "BGNET"
                    },
                    {
                        "id": "6",
                        "name": "GUEST"
                    }
                ],
                "vrfZonesMap": {
                    "0": {
                        "0": {
                            "id": 0,
                            "name": "Default"
                        },
                        "5": {
                            "id": 33,
                            "name": "BGNET"
                        },
                        "6": {
                            "id": 34,
                            "name": "GUEST"
                        }
                    },
                    "5": {
                        "0": {
                            "id": 25,
                            "name": "Default"
                        },
                        "5": {
                            "id": 35,
                            "name": "BGNET"
                        },
                        "6": {
                            "id": 36,
                            "name": "GUEST"
                        }
                    },
                    "6": {
                        "0": {
                            "id": 29,
                            "name": "Default"
                        },
                        "5": {
                            "id": 37,
                            "name": "BGNET"
                        },
                        "6": {
                            "id": 38,
                            "name": "GUEST"
                        }
                    }
                },
                "maxInSysBW": "200000",
                "maxObSysBW": "4000",
                "license": {
                    "ecMini": False,
                    "ecPlus": False,
                    "ecTier": "",
                    "ecTierBW": 0,
                    "ecBoost": False,
                    "ecBoostBW": 0,
                    "accountType": "fx",
                    "fx": {}
                }
            },
            "mgmtIfData": {
                "mgmt0": {
                    "dhcp": True,
                    "nexthop": (lab_credentials.get('ip_2242')),
                    "ip": (lab_credentials.get('ip_2248')),
                    "mask": 24
                }
            },
            "modeIfs": [
                {
                    "devNum": "rtr1",
                    "ifName": "lan0",
                    "applianceIPs": [
                        {
                            "ip": (lab_credentials.get('ip_2295')),
                            "mask": 24,
                            "wanNexthop": ("0.0.0.0"),
                            "dhcp": False,
                            "lanSide": True,
                            "wanSide": False,
                            "label": "",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {},
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False,
                            "vlan": 400,
                            "dhcpd": {
                                "type": "server",
                                "server": {
                                    "prefix": (lab_credentials.get('ip_2293') + "/24"),
                                    "ipStart": (lab_credentials.get('ip_2297')),
                                    "ipEnd": (lab_credentials.get('ip_2299')),
                                    "gw": [
                                        (lab_credentials.get('ip_2294'))
                                    ],
                                    "dns": [],
                                    "ntpd": [],
                                    "netbios": [],
                                    "netbiosNodeType": "B",
                                    "maxLease": 3600,
                                    "defaultLease": 3600,
                                    "ip_range": {},
                                    "options": {},
                                    "host": {},
                                    "failover": True
                                },
                                "relay": {
                                    "dhcpserver": [],
                                    "option82": False,
                                    "option82_policy": "append"
                                }
                            }
                        },
                        {
                            "ip": (lab_credentials.get('ip_1608')),
                            "mask": 24,
                            "wanNexthop": ("0.0.0.0"),
                            "dhcp": False,
                            "lanSide": True,
                            "wanSide": False,
                            "label": "",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {},
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False,
                            "vlan": 450,
                            "dhcpd": {
                                "type": "server",
                                "server": {
                                    "prefix": (lab_credentials.get('ip_1606') + "/24"),
                                    "ipStart": (lab_credentials.get('ip_1612')),
                                    "ipEnd": (lab_credentials.get('ip_1615')),
                                    "gw": [
                                        (lab_credentials.get('ip_1607'))
                                    ],
                                    "dns": [
                                        (lab_credentials.get('ip_0385'))
                                    ],
                                    "ntpd": [],
                                    "netbios": [],
                                    "netbiosNodeType": "B",
                                    "maxLease": 3600,
                                    "defaultLease": 3600,
                                    "ip_range": {},
                                    "options": {},
                                    "host": {},
                                    "failover": True
                                },
                                "relay": {
                                    "dhcpserver": [],
                                    "option82": False,
                                    "option82_policy": "append"
                                }
                            }
                        }
                    ]
                },
                {
                    "devNum": "rtr2",
                    "ifName": "wan0",
                    "applianceIPs": [
                        {
                            "ip": (lab_credentials.get('ip_1605')),
                            "mask": 24,
                            "wanNexthop": (lab_credentials.get('ip_1604')),
                            "dhcp": False,
                            "lanSide": False,
                            "wanSide": True,
                            "label": "1",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {
                                "outbound": 4000
                            },
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False
                        }
                    ]
                },
                {
                    "devNum": "rtr3",
                    "ifName": "lan1",
                    "applianceIPs": [
                        {
                            "ip": (lab_credentials.get('ip_2854')),
                            "mask": 30,
                            "wanNexthop": (lab_credentials.get('ip_2855')),
                            "dhcp": False,
                            "lanSide": False,
                            "wanSide": True,
                            "label": "2",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {
                                "outbound": 4000
                            },
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False,
                            "vlan": 100
                        }
                    ]
                },
                {
                    "devNum": "rtr4",
                    "ifName": "lan1",
                    "applianceIPs": [
                        {
                            "ip": (lab_credentials.get('ip_2858')),
                            "mask": 30,
                            "wanNexthop": ("0.0.0.0"),
                            "dhcp": False,
                            "lanSide": True,
                            "wanSide": False,
                            "label": "",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {},
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False,
                            "vlan": 101
                        }
                    ]
                }
            ],
            "dpRoutes": [],
            "vifs": {
                "pppoe": [],
                "bondedIfs": []
            },
            "dhcpFailover": {
                "lan0": {
                    "load_bal_max": 5,
                    "max_resp_delay": 10,
                    "max_unack_updates": 10,
                    "mclt": 360,
                    "my_ip": (lab_credentials.get('ip_1608')),
                    "my_port": 647,
                    "peer_ip": (lab_credentials.get('ip_1609')),
                    "peer_port": 647,
                    "role": "primary",
                    "split": 128
                }
            }
        }
        ecvc_deployment = {
            "sysConfig": {
                "mode": "router",
                "useMgmt0": False,
                "tenG": False,
                "bonding": True,
                "maxBW": 4000,
                "propagateLinkDown": False,
                "singleBridge": False,
                "inline": True,
                "vrfEnable": True,
                "serverPerSegment": True,
                "ifLabels": {
                    "lan": [
                        {
                            "id": "4",
                            "name": "Voice"
                        },
                        {
                            "id": "5",
                            "name": "Data"
                        }
                    ],
                    "wan": [
                        {
                            "id": "1",
                            "name": "MPLS1"
                        },
                        {
                            "id": "2",
                            "name": "INET1"
                        },
                        {
                            "id": "3",
                            "name": "LTE"
                        },
                        {
                            "id": "6",
                            "name": "INET2"
                        },
                        {
                            "id": "7",
                            "name": "MPLS2"
                        }
                    ]
                },
                "haIf": "lan1",
                "zones": [
                    {
                        "id": "25",
                        "name": "Default"
                    },
                    {
                        "id": "28",
                        "name": "Unknown"
                    },
                    {
                        "id": "29",
                        "name": "Default"
                    },
                    {
                        "id": "32",
                        "name": "Unknown"
                    },
                    {
                        "id": "33",
                        "name": "BGNET"
                    },
                    {
                        "id": "34",
                        "name": "GUEST"
                    },
                    {
                        "id": "35",
                        "name": "BGNET"
                    },
                    {
                        "id": "36",
                        "name": "GUEST"
                    },
                    {
                        "id": "37",
                        "name": "BGNET"
                    },
                    {
                        "id": "38",
                        "name": "GUEST"
                    }
                ],
                "vrfs": [
                    {
                        "id": "0",
                        "name": "Default"
                    },
                    {
                        "id": "5",
                        "name": "BGNET"
                    },
                    {
                        "id": "6",
                        "name": "GUEST"
                    }
                ],
                "vrfZonesMap": {
                    "0": {
                        "0": {
                            "id": 0,
                            "name": "Default"
                        },
                        "5": {
                            "id": 33,
                            "name": "BGNET"
                        },
                        "6": {
                            "id": 34,
                            "name": "GUEST"
                        }
                    },
                    "5": {
                        "0": {
                            "id": 25,
                            "name": "Default"
                        },
                        "5": {
                            "id": 35,
                            "name": "BGNET"
                        },
                        "6": {
                            "id": 36,
                            "name": "GUEST"
                        }
                    },
                    "6": {
                        "0": {
                            "id": 29,
                            "name": "Default"
                        },
                        "5": {
                            "id": 37,
                            "name": "BGNET"
                        },
                        "6": {
                            "id": 38,
                            "name": "GUEST"
                        }
                    }
                },
                "maxInSysBW": "200000",
                "maxObSysBW": "4000",
                "license": {
                    "ecMini": False,
                    "ecPlus": False,
                    "ecTier": "",
                    "ecTierBW": 0,
                    "ecBoost": False,
                    "ecBoostBW": 0,
                    "accountType": "fx",
                    "fx": {}
                }
            },
            "mgmtIfData": {
                "mgmt0": {
                    "dhcp": True,
                    "nexthop": (lab_credentials.get('ip_2242')),
                    "ip": (lab_credentials.get('ip_2249')),
                    "mask": 24
                }
            },
            "modeIfs": [
                {
                    "devNum": "rtr1",
                    "ifName": "lan0",
                    "applianceIPs": [
                        {
                            "ip": (lab_credentials.get('ip_2296')),
                            "mask": 24,
                            "wanNexthop": ("0.0.0.0"),
                            "dhcp": False,
                            "lanSide": True,
                            "wanSide": False,
                            "label": "",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {},
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False,
                            "vlan": 400,
                            "dhcpd": {
                                "type": "server",
                                "server": {
                                    "prefix": (lab_credentials.get('ip_2293') + "/24"),
                                    "ipStart": (lab_credentials.get('ip_2297')),
                                    "ipEnd": (lab_credentials.get('ip_2299')),
                                    "gw": [
                                        (lab_credentials.get('ip_2294'))
                                    ],
                                    "dns": [],
                                    "ntpd": [],
                                    "netbios": [],
                                    "netbiosNodeType": "B",
                                    "maxLease": 3600,
                                    "defaultLease": 3600,
                                    "ip_range": {},
                                    "options": {},
                                    "host": {},
                                    "failover": True
                                },
                                "relay": {
                                    "dhcpserver": [],
                                    "option82": False,
                                    "option82_policy": "append"
                                }
                            }
                        },
                        {
                            "ip": (lab_credentials.get('ip_1609')),
                            "mask": 24,
                            "wanNexthop": ("0.0.0.0"),
                            "dhcp": False,
                            "lanSide": True,
                            "wanSide": False,
                            "label": "",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {},
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False,
                            "vlan": 450,
                            "dhcpd": {
                                "type": "server",
                                "server": {
                                    "prefix": (lab_credentials.get('ip_1606') + "/24"),
                                    "ipStart": (lab_credentials.get('ip_1612')),
                                    "ipEnd": (lab_credentials.get('ip_1615')),
                                    "gw": [
                                        (lab_credentials.get('ip_1607'))
                                    ],
                                    "dns": [
                                        (lab_credentials.get('ip_0385'))
                                    ],
                                    "ntpd": [],
                                    "netbios": [],
                                    "netbiosNodeType": "B",
                                    "maxLease": 3600,
                                    "defaultLease": 3600,
                                    "ip_range": {},
                                    "options": {},
                                    "host": {},
                                    "failover": True
                                },
                                "relay": {
                                    "dhcpserver": [],
                                    "option82": False,
                                    "option82_policy": "append"
                                }
                            }
                        }
                    ]
                },
                {
                    "devNum": "rtr2",
                    "ifName": "lan1",
                    "applianceIPs": [
                        {
                            "ip": (lab_credentials.get('ip_2855')),
                            "mask": 30,
                            "wanNexthop": ("0.0.0.0"),
                            "dhcp": False,
                            "lanSide": True,
                            "wanSide": False,
                            "label": "",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {},
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False,
                            "vlan": 100
                        }
                    ]
                },
                {
                    "devNum": "rtr3",
                    "ifName": "wan0",
                    "applianceIPs": [
                        {
                            "ip": (lab_credentials.get('ip_1623')),
                            "mask": 24,
                            "wanNexthop": (lab_credentials.get('ip_1622')),
                            "dhcp": False,
                            "lanSide": False,
                            "wanSide": True,
                            "label": "2",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {
                                "outbound": 4000
                            },
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False
                        }
                    ]
                },
                {
                    "devNum": "rtr4",
                    "ifName": "lan1",
                    "applianceIPs": [
                        {
                            "ip": (lab_credentials.get('ip_2857')),
                            "mask": 30,
                            "wanNexthop": (lab_credentials.get('ip_2858')),
                            "dhcp": False,
                            "lanSide": False,
                            "wanSide": True,
                            "label": "1",
                            "harden": 0,
                            "behindNAT": "none",
                            "maxBW": {
                                "outbound": 4000
                            },
                            "zone": 0,
                            "comment": "",
                            "vrf": 0,
                            "proxy_arp": False,
                            "vlan": 101
                        }
                    ]
                }
            ],
            "dpRoutes": [],
            "vifs": {
                "pppoe": [],
                "bondedIfs": []
            },
            "dhcpFailover": {
                "lan0": {
                    "load_bal_max": 5,
                    "max_resp_delay": 10,
                    "max_unack_updates": 10,
                    "mclt": 300,
                    "my_ip": (lab_credentials.get('ip_1609')),
                    "my_port": 647,
                    "peer_ip": (lab_credentials.get('ip_1608')),
                    "peer_port": 647,
                    "role": "secondary",
                    "split": 128
                }
            }
        }
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecva_ne, ecva_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecvc_ne, ecvc_deployment)
        time.sleep(90)

    def test_add_delete_intf(self):
        self.setupHAWithDHCP()
        self.verifyTunnelForHA()
        time.sleep(30)
        for i in range(0,30):
            self.add_interface()
            self.step.genStep("Verify that DHCP Server process is started")
            applianceCliToShell(self.spsessions[0])
            ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
            if "defunct" in ret:
                self.step.genInfo("DHCP Server process is NOT started and in Defunct state")
            applianceShellToCli(self.spsessions[0])
            self.delete_intf()
            time.sleep(30)
            self.readd_intf_with_dhcp_failover()
            time.sleep(120)
            self.verifyFailoverStateNormal()

        self.restoreDeployment()

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
