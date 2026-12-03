import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_nat_scale_temp import SystemVxoaNATScaleTemp


pytestmark = [
    pytest.mark.system_test_vxoa_NAT_scale_automation,
    pytest.mark.system_test_vxoa_NAT_scale_automation_512_cases,
    pytest.mark.test_99_NAT_teardown
]
class Test99NATTeardown(SystemVxoaNATScaleTemp):
    """
    NAT scale Teardwon
    Description:remove BIO and Restore Deployment page.
    Supported Version: <redacted-ip>+
    author: Jkumar

    """

    def setUp(self):
        self.init()
        self.json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.appliance_a1)
        self.json_data_a2 = applianceGetBySp(RestURL.DEPLOYMENT, self.appliance_a2)
        self.json_data_b = applianceGetBySp(RestURL.DEPLOYMENT, self.appliance_b)
        self.json_data['modeIfs'] = modeif_A
        self.json_data_a2['modeIfs'] = modeif_A2
        self.json_data_b['modeIfs'] = modeif_b



    def test_99_NAT_teardown(self):
        self.step.genStep('Delete  BIO')
        self.removeBIO()

    def tearDown(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.json_data, self.appliance_a1)
        appliancePostBySp(RestURL.DEPLOYMENT, self.json_data, self.appliance_a2)
        appliancePostBySp(RestURL.DEPLOYMENT, self.json_data_b, self.appliance_b)

modeif_A = [
    {
      "devNum": "rtr1",
      "ifName": "lan0",
      "applianceIPs": [
        {
          "ip": (lab_credentials.get('ip_0738')),
          "mask": 24,
          "wanNexthop": ("0.0.0.0"),
          "dhcp": False,
          "lanSide": True,
          "wanSide": False,
          "label": "",
          "harden": 0,
          "behindNAT": "none",
          "maxBW": {},
          "zone": 11,
          "comment": "",
          "vrf": 0,
          "proxy_arp": False
        }
      ]
    },
    {
      "devNum": "rtr2",
      "ifName": "lan2",
      "applianceIPs": [
        {
          "ip": (lab_credentials.get('ip_0741')),
          "mask": 24,
          "wanNexthop": (lab_credentials.get('ip_0742')),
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
          "proxy_arp": False
        }
      ]
    },
    {
      "devNum": "rtr3",
      "ifName": "wan0",
      "applianceIPs": [
        {
          "ip": (lab_credentials.get('ip_0737')),
          "mask": 24,
          "wanNexthop": (lab_credentials.get('ip_0736')),
          "dhcp": False,
          "lanSide": False,
          "wanSide": True,
          "label": "1",
          "harden": 0,
          "behindNAT": "none",
          "maxBW": {
            "inbound": 1000000,
            "outbound": 1000000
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
      "ifName": "wan1",
      "applianceIPs": [
        {
          "ip": (lab_credentials.get('ip_2175')),
          "mask": 24,
          "wanNexthop": (lab_credentials.get('ip_2174')),
          "dhcp": True,
          "lanSide": False,
          "wanSide": True,
          "label": "2",
          "harden": 0,
          "behindNAT": "none",
          "maxBW": {
            "inbound": 1000000,
            "outbound": 1000000
          },
          "zone": 0,
          "comment": "",
          "vrf": 0,
          "version": 4
        }
      ]
    },
    {
      "devNum": "rtr5",
      "ifName": "lan3",
      "applianceIPs": [
        {
          "ip": (lab_credentials.get('ip_0763')),
          "mask": 24,
          "wanNexthop": ("0.0.0.0"),
          "dhcp": False,
          "lanSide": True,
          "wanSide": False,
          "label": "",
          "harden": 0,
          "behindNAT": "none",
          "maxBW": {
            "inbound": 1000000,
            "outbound": 1000000
          },
          "zone": 0,
          "comment": "",
          "vrf": 0,
          "proxy_arp": False
        }
      ]
    }
  ]

modeif_A2= [
    {
      "devNum": "rtr1",
      "ifName": "lan0",
      "applianceIPs": [
        {
          "ip": (lab_credentials.get('ip_0739')),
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
          "proxy_arp": False
        }
      ]
    },
    {
      "devNum": "rtr2",
      "ifName": "lan2",
      "applianceIPs": [
        {
          "ip": (lab_credentials.get('ip_0746')),
          "mask": 24,
          "wanNexthop": (lab_credentials.get('ip_0747')),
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
          "proxy_arp": False
        }
      ]
    },
    {
      "devNum": "rtr3",
      "ifName": "wan0",
      "applianceIPs": [
        {
          "ip": (lab_credentials.get('ip_0745')),
          "mask": 24,
          "wanNexthop": (lab_credentials.get('ip_0744')),
          "dhcp": False,
          "lanSide": False,
          "wanSide": True,
          "label": "",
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
      "ifName": "wan1",
      "applianceIPs": [
        {
          "ip": (lab_credentials.get('ip_2228')),
          "mask": 24,
          "wanNexthop": (lab_credentials.get('ip_2227')),
          "dhcp": True,
          "lanSide": False,
          "wanSide": True,
          "label": "",
          "harden": 0,
          "behindNAT": "none",
          "maxBW": {
            "outbound": 4000
          },
          "zone": 0,
          "comment": "",
          "vrf": 0,
          "version": 4
        }
      ]
    }
  ]

modeif_b = [
    {
      "devNum": "rtr1",
      "ifName": "lan0",
      "applianceIPs": [
        {
          "ip": (lab_credentials.get('ip_0752')),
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
          "proxy_arp": False
        }
      ]
    },
    {
      "devNum": "rtr2",
      "ifName": "lan1",
      "applianceIPs": [
        {
          "ip": (lab_credentials.get('ip_0754')),
          "mask": 24,
          "wanNexthop": (lab_credentials.get('ip_0755')),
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
          "proxy_arp": False
        }
      ]
    },
    {
      "devNum": "rtr3",
      "ifName": "wan0",
      "applianceIPs": [
        {
          "ip": (lab_credentials.get('ip_0750')),
          "mask": 24,
          "wanNexthop": (lab_credentials.get('ip_0749')),
          "dhcp": False,
          "lanSide": False,
          "wanSide": True,
          "label": "1",
          "harden": 0,
          "behindNAT": "none",
          "maxBW": {
            "inbound": 1000000,
            "outbound": 1000000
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
      "ifName": "wan1",
      "applianceIPs": [
        {
          "ip": (lab_credentials.get('ip_2176')),
          "mask": 24,
          "wanNexthop": (lab_credentials.get('ip_2174')),
          "dhcp": True,
          "lanSide": False,
          "wanSide": True,
          "label": "2",
          "harden": 0,
          "behindNAT": "none",
          "maxBW": {
            "inbound": 1000000,
            "outbound": 1000000
          },
          "zone": 0,
          "comment": "",
          "vrf": 0,
          "version": 4
        }
      ]
    }
  ]