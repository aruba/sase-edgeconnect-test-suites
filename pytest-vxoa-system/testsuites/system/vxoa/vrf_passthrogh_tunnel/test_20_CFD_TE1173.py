import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_PassThroughTunnels,
    pytest.mark.test_20_CFD_TE1173
]
class test_20_CFD_TE1173(SystemVrfPassThroughTunnelTemp, TestCase):
    """
Category/group:Passthrough_Tunnels
Task-id : TE1173
Bug-id : VXOA-70139
Steps to Reproduce:
1.Create bonded tunnels by using link bonding policy under Overlays using at least 2 different interfaces (say MPLS1 and INET1 labels)
2.Verify bonded tunnel creation using tunbug no2
3.If MPLS1 has been used then shutdown on wanem side and reboot the appliance
4.After appliance comes up check for logs which look like :-[tunneld.NOTICE]: bon_tun_state_up_active() tunnel 84:bondedTunnel_1120 Bonded Tunnel moved to down state as no active bound tunnels found, peer id 0
5.Verification - After the fix such  tunneld.NOTICE logs should not be seen when the above steps are repeated
author: vasundhara
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.rest = GmsRest()
        self.sp_name = [self.sps[0]['name'], self.sps[1]['name']]
        logger.info(self.sp_name)
        self.nepk2 = self.rest.getAppliancesNepk(self.sp_name[1])
        self.nepk1 = self.rest.getAppliancesNepk(self.sp_name[0])
        self.wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
        ssh_private_key = None
        self.wanem_session = session.Wan_Emulator(self.wanems[0], ssh_private_key=ssh_private_key)

    def test_20_CFD_TE1173(self):
        self.createBIO_vrf()
        rest = GmsRest()
        wanLables = rest.getWANLabels()
        if 'MPLS1' in wanLables:
            self.create_label(type="wan", name="MPLS1")
        elif 'MPLS2' in wanLables:
            self.create_label(type="wan", name="MPLS2")
        elif 'INET1' in wanLables:
            self.create_label(type="wan", name='INET1', active=True, topology=0)

        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[1], lable="MPLS2", type="wan")
        self._add_Lan_WAN_label(interface="wan0",sp=self.sps[2],lable="MPLS1",type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[2], lable="INET1", type="wan")
        self._add_Lan_WAN_label(interface="wan2", sp=self.sps[2], lable="MPLS2", type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable="INET1", type="wan")


        output = self.spsessions[0].execute("tunbug no2")
        assert output, "No output from 'tunbug no2'"
        assert "Bonded tunnels by peer and overlay ids" in output, "Bonded tunnel table missing"
        assert "Peer(index)" in output and "Overlays" in output, "Table headers missing"

        self.step.genInfo("Shutdown the MPLS1 on wanem side")
        self.wanem_session.execute("ifconfig eth1 down")
        self.step.genInfo("Reboot the appliance")
        self.step.genStep("Reboot the ECVA1 appliance.")
        self.spsessions[0].execute('reboot')
        self.step.genStep("Wait 150 seconds to reboot appliance")
        time.sleep(150)
        self.step.genStep("Regain appliance session")
        self.spsessions[0].close()

        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsessions[0].execute("_spsshell")
        output = self.spsessions[0].execute("cat /var/log/messages | grep tunneld.NOTICE | grep bon_tun")
        assert "[tunneld.NOTICE]: bon_tun_state_up_active()" not in output, \
        "Found unwanted log '[tunneld.NOTICE]: bon_tun_state_up_active()' in output: {}".format(output)
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def tearDown(self):
        try:
            self.step.genInfo("Enable the MPLS1 on wanem side")
            self.wanem_session.execute("ifconfig eth1 up")
            self.step.genStep("Abort Traffic")
            self.abortTraffic()
            self.gmsrest.removeApplyOverlay()
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
