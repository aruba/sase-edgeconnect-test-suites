import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_TE_1021_ipsla_Non_Def_Seg_PING_monitor
]
class test_CFD_TE_1021_ipsla_Non_Def_Seg_PING_monitor(SystemVxoaVRFTemp, TestCase):
    """
    set monitor type= ip_monitor, ip-monitor =tga[datapath] ,interface =lan2 ,{ Ka,up threshold,dn threshold ,interval} = defaults, down action= raise alarm tunnel ,up-action=clear alarm
    author: Natasha
    """
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga2'], params_match_rule='full')
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a')
        ]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sess = self.spsessions[0]

        self.ip_monitor = (lab_credentials.get('ip_1700'))

        self.interface = "lan2"
        self.keep_alive_interval = 1


        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = ''
        for appliance in self.appliances:
            if 'ecva' in appliance['hostName']:
                self.nepks = appliance['id']
        self.skip_errors = True
        self.before()



    def before(self):
        self.gmsresturl = GmsRestURL()
        self.gmsrest = GmsRest()
        self.step.genStep("Removing applied pverlays from the appliances and deleting the overlay")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.__enableSubnetSharingAndAddLocal()
        self.init()
        self.vrf_init()
        self.enable_vrf()
        self.add_segments(self.all_segments[1:])
        self.enableSubnetSharing_vrf(sps=[self.sps[0]])
        self.seg_id = self.get_segment_id(segment="red")
        self.Update_vrf_deployment(self.sps[0], self.interface, self.seg_id)


    def Update_vrf_deployment(self,session,interface,vrf,vrf_zone_id=None):

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
        if vrf_zone_id==None:
            vrf_zone = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
            zone_id=vrf_zone[str(vrf)]["0"]["id"]
        else:
            zone_id=vrf_zone_id
        for i in json_data["modeIfs"]:
            if i["ifName"]==interface:
                logger.info(i["applianceIPs"][0]["vrf"])
                for j in i["applianceIPs"]:
                    j["vrf"]=vrf
                    j["zone"] = zone_id
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, session)

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))


    def configpingIPSLA(self):
        json_data = {}
        ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % self.nepks, json_data)
        self.step.genStep("Remove all IPSLA by GMS Response: %s" % ret)

        self.step.genStep('Add IP SLA rule for HTTP Ping monitor on appliance.')
        json_data = {"MGR_ip-monitor_2": {"mgrName": "MGR_ip-monitor_2",
                     "operation": {
                     "OPR_ip-monitor_3": {"type": "ip-monitor", "ip-monitor-ip": self.ip_monitor, "ka": self.keep_alive_interval, "sample-int": 3,
                                 "up-thresh": 3, "dn-thresh": 3, "loss-up-thresh": "0", "loss-dn-thresh": "0",
                                 "rtt-up-thresh": "0", "rtt-dn-thresh": "0", "port-name": self.interface,
                                 "metric-combination": "metric-or"}}, "upAction": "def-alarm", "downAction": "alarm",
                              "enable": True, "enabeStr": "Yes", "comment": "", "interval": 3, "gms_marked": False}}
        ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % self.nepks, json_data)
        self.step.genStep("Create IPSLA by GMS Response: %s" % ret)

    def __checkUI(self, state):
        ret = getGmsRestSession(GmsRestURL.IPSLA_STATE_MANAGERS % self.nepks)
        self.step.genInfo(ret)
        assert_true(ret["MGR_ip-monitor_2"]['curr_status_detail'] == state)

    def checkDownResults(self):
        for i in range(30):
            response = self.sess.execute("show tunnel %s summary" % self.pt_name)
            count = response.count("Down - IP SLA Disabled")
            count1 = response.count("Up - IP SLA Disabled")
            if count == 1 or count1 == 1:
                self.__checkUI("Down")
                self.step.genInfo("IP SLA disable the tunnel.")
                return
            else:
                time.sleep(2)
        assert_true(False, 'Disable tunnel failed.')

    def checkIPSLAStateUp(self, loop=30):
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status' % i)
            status = self.getIPTrackingStatus()
            if status['Oper Status'] == 'Up':
                self.step.genStep("Oper Status Up ")
                return
            else:
                time.sleep(2)
        assert_true(False, "Status is not Up over 30 times.")

    def getIPTrackingStatus(self):
        sess = self.spsessions[0]

        response = sess.execute("show ip-tracking manager")
        lines = response.splitlines()
        status = {}
        for line in lines:
            if ":" in line:
                fields_array = line.split(':')
                status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()

        return status

    def shutdownInterfaceForPing(self):
            self.step.genStep('Shut down interface on eth1 of tg')
            interfaceDownCmd = 'ifconfig eth1 down'
            self.step.genInfo(interfaceDownCmd)
            self.tga['tgsess'].execute(interfaceDownCmd)
            time.sleep(10)

    def checkIPSLAStateDown(self, loop=30):
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status' % i)
            status = self.getIPTrackingStatus()
            if status['Oper Status'] == 'Down':
                self.step.genStep("Oper Status Down ")
                return
            else:
                time.sleep(2)
        assert_true(False, "Status is not Down over 30 times.")


    def upInterface(self):
        self.step.genStep('Shut down interface on eth1 of tg')
        interfaceDownCmd = 'ifconfig eth1 up'
        self.step.genInfo(interfaceDownCmd)
        self.tga['tgsess'].execute(interfaceDownCmd)
        time.sleep(10)

    def deleteIPSLARule(self):
        sess = self.spsessions[0]
        mgr_monitor = self.mgr_ip_monitor
        opr_monitor = self.opr_ip_monitor

        self.step.genStep('Delete IP SLA on appliance')
        sess.execute('no ip-tracking action %s' % self.dn_action)
        if self.attributes_type == 'tun-up':
            sess.execute('no ip-tracking action %s' % self.up_action)
        if self.up_action == 'UP_ACTION_tun-up_6':
            sess.execute('no ip-tracking action %s' % self.up_action)
        sess.execute('no ip-tracking manager %s' % mgr_monitor)
        sess.execute('no ip-tracking operation %s' % opr_monitor)
        time.sleep(10)


    def test_CFD_TE_1021_ipsla_Non_Def_Seg_PING_monitor(self):
        self.configpingIPSLA()
        time.sleep(120)
        self.__checkUI("Up")
        self.checkIPSLAStateUp()
        self.shutdownInterfaceForPing()
        time.sleep(120)
        self.__checkUI("Down")
        self.checkIPSLAStateDown()


    def tearDown(self):
        try:
            list(map(lambda x: x.close(), self.spsessions))
            self.upInterface()
            postGmsRestSession("appliance/rest?nePk=%s&url=ipsla/config/managers" % self.nepks, {})
            self.Update_vrf_deployment(self.sps[0], self.interface, 0)
            self.seg_id = self.get_segment_id(segment="red")
            self.step.genStep('Delete Red Segment')
            tail_url = self.gmsresturl.VRF_SEGMENTS_ID % self.seg_id
            deleteGmsRestSession(tail_url)
            self.step.genStep('Disable Vrf')
            self.disable_vrf()

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)