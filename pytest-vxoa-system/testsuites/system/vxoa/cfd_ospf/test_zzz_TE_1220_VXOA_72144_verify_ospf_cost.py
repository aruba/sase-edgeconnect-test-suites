import lab_credentials
import pytest
import re
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_cfd,
    pytest.mark.test_TE_1220_VXOA_72144_verify_ospf_cost
]
class test_TE_1220_VXOA_72144_verify_ospf_cost(SystemVxoaTemp, TestCase):
    """
    Steps:
    1.Create a loopback interface
    2.Add this loopback interface to the OSPF with the deafult values ( cost = 1). Check the “ sh ospf debug”
    3.Admin down this loopback interface in OSPF configuration and save it
    4.Now reboot the appliance,Once the Appliance comes up, check the “ sh ospf debug” output
    5.Now Bring Admin Up this loopback interface and verify 'sh ospf debug' output

    author: vikas
    Category/group:OSPF
    Feature:OSPF
    CFD: VXOA-72144 & TE-1220
    Supported version: 9.3.0+
        """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = ApMgmGlobals.getallAppliance()
        self.tb_data = ApMgmGlobals.getTestbed().testbed
        self.loopback_interface_name='lo123'
        self.loopback_ip_addr=(lab_credentials.get('ip_1360'))

    def test_TE_1220_VXOA_72144_verify_ospf_cost(self):
        self.step.genStep("Verify VXOA-72144")
        self.ecva_details={}
        for i in self.sps:
            if 'ecva' in i['name']:
                self.ecva_details=i
        self.step.genStep("Create loopback interface")
        self.addloopback(self.ecva_details,self.loopback_interface_name,self.loopback_ip_addr,mask='32')
        time.sleep(30)
        self.step.genStep("Configure ospf on appliance ECVA")
        self.configOspf(self.ecva_details)
        self.addOspfInterface(self.ecva_details,self.loopback_interface_name,admin_status=True)
        time.sleep(30)
        self.step.genStep("Verify the value of cost on cli output")
        sp_session = session.Appliance(self.ecva_details)
        self.output=sp_session.execute('sh ospf debug')
        match=re.search(r'Cost\s*:\s*(\d+)',self.output)
        assert_true(match.group(1) == '1',"Cost value is not as expected")
        self.step.genStep("Bring the ospf interface down and reboot the appliance")
        self.UpdateInterfaceStatus(self.ecva_details, status=False, interface_name=self.loopback_interface_name)
        time.sleep(30)
        sp_session.execute('wr m')
        sp_session.execute('reboot')
        time.sleep(180)
        self.step.genStep("Verify the value for cost again after rebooting")
        sp_session = session.Appliance(self.ecva_details)
        self.output = sp_session.execute('sh ospf debug')
        match = re.search(r'Cost\s*:\s*(\d+)', self.output)
        assert_true(match.group(1) == '1', "Cost value is not as expected for OSPF")
        self.step.genStep("Bring the ospf interface UP and verify the value for cost again")
        self.UpdateInterfaceStatus(self.ecva_details,status=True, interface_name=self.loopback_interface_name)
        time.sleep(30)
        self.output = sp_session.execute('sh ospf debug')
        match = re.search(r'Cost\s*:\s*(\d+)', self.output)
        assert_true(match.group(1) == '1', "Cost value is not as expected for OSPF")
        sp_session.close()

    def tearDown(self):
        self.step.genStep("Remove the ospf config on ECVA")
        self.step.genInfo("Removing interface")
        rest_data = {}
        segment_id = self.get_segment_id('Default')
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, self.ecva_details)
        self.step.genInfo("Removing the area")
        rest_data[str(segment_id)]={}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, rest_data, self.ecva_details)
        self.step.genInfo("Disable Ospf on the appliance")
        rest_data = {"redistMapToOSPF": 'default_rtmap_to_ospf', "enable": False, "routerId": (lab_credentials.get('ip_0381')), "opaque_enable": False}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, self.ecva_details)
        self.step.genStep("Remove the loopback interface on ecva")
        self.deleteLoopback(self.ecva_details)

    def addloopback(self, sp, inf, ipaddr, mask, admin=True, label="", zone='0'):
        self.step.genStep("Add loopback interfacce")
        data_loopback = {inf: {"nmask": mask, "zone": zone, "admin": admin, "label": label, "ipaddr": ipaddr}}
        nepk = self.getApplianceID(sp['name'])
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_LOOPBACK % nepk, data_loopback)
        self.step.genInfo(ret)

    def deleteLoopback(self, sp):
        self.step.genStep("Delete loopback interfacce")
        nepk = self.getApplianceID(sp['name'])
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_LOOPBACK % nepk, {})
        self.step.genInfo(ret)

    def configOspf(self, sp, segment='Default', redist_map='default_rtmap_to_ospf', rtr_id=(lab_credentials.get('ip_0381')), opaque_enable=False):
        self.step.genStep('Configure OSPF on the %s segment on the appliance %s.' % (segment, sp['name']))
        rest_data = {"redistMapToOSPF": redist_map, "enable": True, "routerId": rtr_id, "opaque_enable": opaque_enable}
        segment_id = self.get_segment_id(segment)
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, sp)
        self.step.genInfo("Configuring Area")
        area=('0.0.0.0')
        area_type=0
        self.step.genStep('Configure OSPF Area %s on the %s segment on the appliance %s' % (area, segment_id, sp['name']))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, sp)
        rest_data[str(segment_id)][area] = {"area_type": area_type}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, rest_data, sp)

    def get_segment_id(self, segment='Default'):
        segments = self.get_segments(detail=True)
        for seg in segments:
            if seg['name'] == segment:
                return seg['id']

    def get_segments(self, detail=True):
        self.step.genInfo("Fetching existing segments ")
        segments = getGmsRestSession(GmsRestURL.VRF_SEGMENTS)
        if detail is True:
            return list(segments.values())
        else:  # Return only segment ids
            return list(segments.keys())

    def addOspfInterface(self, sp, interface, segment='Default', cost=1, area=('0.0.0.0'),auth_type='None',
                         priority=1, transmit_delay=1, retransmit_interval=4, hello_interval=10, dead_interval=40,admin_status=True):
        data = {
                "cost": cost,
                "area": area,
                "authType": auth_type,
                "priority": priority,
                "transmitDelay": transmit_delay,
                "retransmitInterval": retransmit_interval,
                "helloInterval": hello_interval,
                "deadInterval": dead_interval,
                "adminStatus": admin_status
              }
        self.step.genStep(f'Configure OSPF interface {interface} on the {segment} segment on the appliance {sp["name"]} when admin status is {admin_status}')
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        rest_data[interface] = data
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)
    def UpdateInterfaceStatus(self,sp,status=None,segment='Default',interface_name=None):
        if interface_name is None:
            return
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        rest_data[interface_name]['adminStatus'] = status
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)
