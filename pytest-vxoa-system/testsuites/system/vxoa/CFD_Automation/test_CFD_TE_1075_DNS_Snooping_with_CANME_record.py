import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_TE_1075_DNS_Snooping_with_CANME_record
]
class TestCFDTE1075DNSSnoopingWithCANMERecord(SystemVxoaTemp, TestCase):
    """
    VXOA-:Test case for CFD TE-1075/VXOA-68019
    author: jkumar
    Supported version: VXOA <redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>

    Feature: dns snooping with cname.
    Description : A record not snooped when response also has a CNAME entry in it
      steps:
     Prerequisite:
     1. Add the following to named.rfc1912 file on dns server side
     zone "example.com" IN {
        type master;
        file "/etc/named/example.forward.zone";
         allow-update { none; };
      };
    2.create file example.forward.zone add below content.
    [root@autovrf-tgc2 ~]# cat /etc/named/example.forward.zone
        $TTL 1D
        @       IN SOA  vrf5-tgc2.example.com  root.vrf5-tgc2.example.com (
                                                0       ; serial
                                                1D      ; refresh
                                                1H      ; retry
                                                1W      ; expire
                                                3H )    ; minimum
        @        IN  NS      vrf5-tgc2.example.com.
        vrf5-tgc2 IN  A       <redacted-ip>
        dnsserver.example.com. IN  CNAME   vrf5-tgc2.example.com.
        3. [root@autovrf-tgc2 ~]# service nmaed restart
        4. named service must be installed.

        Steps to Repro:

        1.ping alias.
        2.Check flow page AVC/DNS->DNS.
        3.Verify tunbug nf9 output.

    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.base_init()
        self.drive_data_VXOA = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata_VXOA_56117.csv")
        # self.HA_appliances = self.drive_data_VXOA['HA_appliances']
        self.traffic_endpoints = self.drive_data_VXOA['traffic_endpoints']
        self.ports = ["8000"]
        self.tgs = self.drive_data_VXOA['traffic_endpoints']
        self.dep_label_ids = ['1', '2']
        self.flow_ips = self.drive_data_VXOA['flow_ips']
        self.domain = "dnsserver.example.com"
        self.value = 'dnsserver.example.com (DNS snooped)'
        self.add_nameserver_tg(tg=self.tgs[0], nameserver=self.flow_ips[1])


    def test_CFD_TE_1075_DNS_Snooping_with_CANME_record(self):
        self.createBIO()
        self.applyBIO(BIO="Catchall", sps=[self.sps[0],self.sps[2]])
        time.sleep(90)
        self.step.genStep("On appliance dns cache flush")
        self.allspsessions[0].execute("dns cache flush")
        self.step.genStep("ping url")
        self.sendallTraffic(src_ip=self.flow_ips[0], dst_ip=self.domain, src=self.tgs[0], dst=self.tgs[1])
        time.sleep(30)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': 'Catchall'
             },
            {'section': 'AVC/DNS',
             'sub_section': 'DNS',
             'flow_field': 'First Packet Dst Domain',
             'value': self.domain  #VXOA-75517 snooped word removed
             }
        ]
        self.step.genStep("verfiy flow details:%s" % expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], port=0, sp=self.sps[2],
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))

        self.validate_ping_traffic()
        out = self.allspsessions[0].execute("tunbug gn")
        self.step.genStep("Verify tunbug gn for dns entry")
        assert_true(self.domain in str(out))

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.abortTraffic()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_nameserver_tg(tg=self.tgs[0], nameserver=self.flow_ips[1])