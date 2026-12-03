import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.system_test_scale_automation,
    pytest.mark.test_system_automation_scale_ipsla,
    pytest.mark.skip()
]
class TestSystemTestAutomationScaleIpSLA(SystemVxoaSystemTestAutomationTemp,TestCase):
    """
    VXOA-61440:

    Test case to scale max supported 100 inbound port forwarding rules per appliance
    """

    def init(self):
        self.vrf_count=75


    def test_systest_scale_ipsla(self):
        #self.vrf_count=75
        logger.info("scale ipsla")
        data={}
        #
        # for i in range(1,6000):
        #     data["MGR_port-monitor_"+str(i)]= { "operation": {"OPR_port-monitor_"+str(i+1): {"type": "port-monitor","port-name": "wan0"}},"upAction": "def-alarm",
        #                                 "downAction": "alarm",
        #                                 "enable": True,
        #                                 "comment": "test",
        #                                 "interval": "30",
        #                                 "gms_marked": False
        #                                 }
        # appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, data, self.sp1)
        # #
        # for i in range(1,1000):
        #     applianceRestDeleteBySp(RestURL.IPSLA_CONFIG_MANAGERS+"/"+"MGR_port-monitor_"+str(i),self.sp1)
        # data={}
        # appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, data, self.sp1)


        self.spsessions[0].execute("interface lan0 shutdown")
        self.tga_ses[1].execute("ifdown eth1")
        for i in range(1,501):
            data["MGR_port-monitor_"+str(i)]= { "operation": {"OPR_port-monitor_"+str(i+1): {"type": "port-monitor","port-name": "lan0"}},"upAction": "def-alarm",
                                        "downAction": "alarm",
                                        "enable": True,
                                        "comment": "test",
                                        "interval": str(i),
                                        "gms_marked": False
                                        }
            data["MGR_ip-monitor_"+str(500+i)]= { "operation": { "OPR_ip-monitor_"+str(i+501): {"type": "ip-monitor","ip-monitor-ip": (lab_credentials.get('ip_2056')), "ka": str(i),"up-thresh": "3", "dn-thresh": "30",
                                    "sample-int": "300",
                                    "loss-up-thresh": "0",
                                    "loss-dn-thresh": "0",
                                    "rtt-up-thresh": "0",
                                    "rtt-dn-thresh": "0",
                                    "port-name": "lan1",
                                    "metric-combination": "metric-or"
                                  }
                                },
                                "upAction": "def-alarm",
                                "downAction": "alarm",
                                "enable": True,
                                "comment": "",
                                "interval": "30",
                                "gms_marked": False
                              }

            data["MGR_http-monitor_"+str(i+1000)]= {
                "operation": {
                    "OPR_http-monitor_"+str(i+1001): {
                        "type": "http-monitor",
                        "http-monitor-url": ("http://" + lab_credentials.get('ip_2057') + ":8000"),
                        "http-timeout": "60",
                        "ka": str(i+5),
                        "up-thresh": "2",
                        "dn-thresh": "3",
                        "port-name": "lan2",
                        "sample-int": "300",
                        "loss-up-thresh": "0",
                        "loss-dn-thresh": "0",
                        "rtt-up-thresh": "0",
                        "rtt-dn-thresh": "0",
                        "metric-combination": "metric-or"
                    }
                },
                "upAction": "def-alarm",
                "downAction": "alarm",
                "enable": True,
                "comment": "",
                "interval": "60",
                "gms_marked": False
            }

        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, data, self.sp1)
        time.sleep(300)
        alarm=getGmsRestSession(GmsRestURL.APPLIANCE_ALARM_COUNT+self.netpk1)
        assert_true(alarm["numOfWarningAlarms"]==500*3)
        self.spsessions[0].execute("no interface lan0 shutdown")
        self.tga_ses[1].execute("ifup eth1")
        self.tga_ses[2].execute(("python -m SimpleHTTPServer 8000 --bind " + lab_credentials.get('ip_2057') + " &"))
        time.sleep(120)
        alarm=getGmsRestSession(GmsRestURL.APPLIANCE_ALARM_COUNT+self.netpk1)
        assert_true(alarm["numOfWarningAlarms"] == 0)
        self.tga_ses[2].execute("pkill SimpleHTTPServer")
        data={}
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, data, self.sp1)


    def tearDown(self):
        pass