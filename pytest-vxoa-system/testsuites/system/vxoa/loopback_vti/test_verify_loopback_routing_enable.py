import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback,
    pytest.mark.test_verify_loopback_routing_enable
]
class TestVerifyLoopbackRoutingEnable(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52907: Loopback-9 Verify that routing protocol can be enables on loopback interface
    author: ytan
    """
    def init(self):
        self.skip_errors = True
        # deleteTunnel(self.spsessions)

    def test_verify_loopback_routing_enable(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genStep("Configure looback interface on Cisco VR1 and ECV1")
        self.createLoopbackInterface(self.spsessions[0], interface_name='lo2', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))
        time.sleep(2)
        self.vrs = createSpecificVRInfo(["auto6-vr1"])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.config_Loopback_VR(self.vrs[0]["vr_sess"])
        self.step.genStep("Enable OSPF area 0 on Wan0 interface of ECV1 and VR1 interface (connected to WAN0), Also enable OSPF with area0 on Cisco & ECV1 loopback interface ")
        self.config_OSPF_VR1(self.vrs[0]["vr_sess"])

        self.config_OSPF_SP1(self.spsessions[0])
        for i in range(30):
            output = self.spsessions[0].execute("show ospf neighbors")
            lines = output.splitlines()
            count = 0
            for line in lines:
                if "Neighbor State" in line and "Up" in line:
                    count = count + 1
                    break
                else:
                    time.sleep(5)
            if count == 1:
                break
        assert_true(count == 1)

        self.step.genStep("Check ospf status on Appliance")
        count = 0
        wan_as_router = False
        for i in range(50):
            count = 0
            output = self.spsessions[0].execute("show ospf interfaces")
            lines = output.splitlines()
            for line in lines:
                if "Admin Status" in line and "Up" in line:
                    count = count + 1
                if "Designated Router" in line and (lab_credentials.get('ip_1511')) in line:
                    wan_as_router = True
            if count == 1 and wan_as_router:
                break
            else:
                time.sleep(4)
        assert_true(count == 1 and wan_as_router)
        self.spsessions[0].execute(("ospf interface lo2 area 0.0.0.0"))

        self.step.genStep("Check ospf interfaces on Appliance")
        count = 0
        lo_as_router = False
        for i in range(50):
            count = 0
            output = self.spsessions[0].execute("show ospf interfaces")
            lines = output.splitlines()
            for line in lines:
                if "Admin Status" in line and "Up" in line:
                    count = count + 1
                if "Designated Router" in line and (lab_credentials.get('ip_0013')) in line:
                    lo_as_router = True
            if count == 2 and lo_as_router:
                break
            else:
                time.sleep(4)
        assert_true(count == 2 and lo_as_router)

        output=""
        for i in range(10):
            output = self.spsessions[0].execute("show subnet ospf")
            if (lab_credentials.get('ip_2507')) not in output:
                time.sleep(5)
            else:
                break
        assert_true((lab_credentials.get('ip_2507')) in output)

        output = ""
        for i in range(10):
            output = self.vrs[0]["vr_sess"].execute("show ip ospf route")
            if (lab_credentials.get('ip_0012') + "/24") not in output:
                time.sleep(5)
            else:
                break
        assert_true((lab_credentials.get('ip_0012') + "/24") in output)

    def config_Loopback_VR(self, vrsession):
        #interface Loopback0
        #ip address <redacted-ip> 255.255.255.0
        loopback_cli=["conf t", "interface Loopback0", ("ip address " + lab_credentials.get('ip_2507') + " 255.255.255.0"), "end", "write"]
        for x in loopback_cli:
            vrsession.execute(x)

    def unconfig_Loopback_VR(self, vrsession):
        loopback_cli = ["conf t", "no interface Loopback0", "end", "write"]
        for x in loopback_cli:
            vrsession.execute(x)

    def config_OSPF_SP1(self, spsession):
        """
           ospf enable
           ospf interface lo2 area <redacted-ip>
           ospf interface lo2 auth-key
           ospf interface lo2 comment
           ospf interface lo2 cost 1
           ospf interface lo2 dead-interval 40
           ospf interface lo2 enable
           ospf interface lo2 hello-interval 10
           ospf interface lo2 message-digest-key 0 md5 *
           ospf interface lo2 retrans-interval 5
           ospf interface lo2 transmit-delay 1
           ospf interface wan0 area <redacted-ip>
           ospf interface wan0 auth-key
           ospf interface wan0 comment
           ospf interface wan0 cost 1
           ospf interface wan0 dead-interval 40
           ospf interface wan0 enable
           ospf interface wan0 hello-interval 10
           ospf interface wan0 message-digest-key 0 md5 *
           ospf interface wan0 retrans-interval 4
           ospf interface wan0 transmit-delay 1
           ospf redistribute local
           ospf router-id <redacted-ip>
        :return:
        """
        ospf_cli=[("ospf router-id " + lab_credentials.get('ip_1511')), ("ospf interface wan0 area 0.0.0.0"), "ospf enable", "wr m"]
        for x in ospf_cli:
            time.sleep(2)
            spsession.execute(x)
        time.sleep(10)

    def unconfig_OSPF_SP1(self, spsession):
        ospf_cli = ["ospf disable", "no ospf interface wan0",
                    "no ospf interface lo2", "wr m"]
        for x in ospf_cli:
            spsession.execute(x)

    def config_OSPF_VR1(self, vrsession):
        """
        router ospf 10
         router-id <redacted-ip>
         network <redacted-ip> 0.0.0.255 area 10
         network <redacted-ip> 0.0.0.255 area 10
         network <redacted-ip> 0.0.0.255 area 10
        """
        self.step.genStep(" Config SP1 wan0 ospf with VR1. ")
        ospfcli = ["config t", "router ospf 10", ("router-id " + lab_credentials.get('ip_1512')),
                   ("network " + lab_credentials.get('ip_0012') + " 0.0.0.255 area 0"),
                   ("network " + lab_credentials.get('ip_1510') + " 0.0.0.255 area 0"),
                   ("network " + lab_credentials.get('ip_2506') + " 0.0.0.255 area 0"), "end", "write"]
        for x in ospfcli:
            vrsession.execute(x, timeout=100)

    def unconfig_OSPF_VR1(self):
        self.step.genStep("Delete ospf on VR8. ")
        ospfcli = ["config t", "no router ospf 10", "end",
                   "write"]
        for x in ospfcli:
            self.vrs[0]['vr_sess'].execute(x, timeout=20)

    def tearDown_Case(self):
        try:
            self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo2')
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            self.unconfig_OSPF_VR1()
            self.unconfig_OSPF_SP1(self.spsessions[0])
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




