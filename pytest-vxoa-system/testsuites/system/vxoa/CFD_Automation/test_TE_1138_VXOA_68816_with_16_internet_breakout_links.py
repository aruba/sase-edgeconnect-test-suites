import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.appliancecli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_TE_1138_VXOA_68816_with_16_internet_breakout_links
]
class test_TE_1138_VXOA_68816_with_16_internet_breakout_links(SystemVxoaTemp, TestCase):
    """
    VXOA-74475 (test_TE_1138_VXOA_68816_with_16_internet_breakout_links)
    Steps :-
        1. Create 16 Interface Labels
        2. Update the deployment Profile
        3. Create & Apply BIO
        4. Check the traffic is taking correct path
        5 . Check CPU Usages and Appliance Status (it is rebooting or not)

    author: Vikas
    Category/group:Deployment & Overlay
    CFD: TE-1138 & VXOA-68816
    Supported version: 9.3.0+

    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.nepks = [self.getApplianceID(self.sp1['name']), self.getApplianceID(self.sp2['name'])]
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.gmsrest = GmsRest()
        self.overlay_name="Test"
        self.testbed_details=GmsTestGlobals().getTestbed()
        self.tga2=self.testbed_details.testbed['components']['autovrf-tga2']
        self.pt_name = "Passthrough_INET1_wan1"
        self.flow_src_ip=self.testbed_details.testbed['parameters']['autovrf-tga2-eth1']
        self.base_init()

    def test_TE_1138_VXOA_68816_with_16_internet_breakout_links(self):
        self.step.genInfo("Saving Deployment data before adding a new interface For TearDown Use")
        self.deployment_data_b=applianceGetBySp(RestURL.DEPLOYMENT,self.sp1)
        self.interface_label_data=getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)

        self.step.genStep("Create Interface Labels")
        self.label_ids=[]
        for i in range (2,17):
            label_name='INET'+str(i)
            wanLables = self.gmsrest.getWANLabels()
            if label_name in wanLables:
                self.label_ids.append(wanLables[label_name])
            else:
                self.create_label(type="wan", name=label_name, active=True, topology=0)
                id=self.get_label_id(label_names=[label_name], int_type="wan")
                self.label_ids.append(id[0])

        self.step.genStep("Update Deployment Profile")
        self.spsessions_1 = ApplianceSession(self.sp1)
        ip_index=80
        for i in self.label_ids:
            interface_ip='10.'+str(ip_index)+'.199.10'
            nexthop_ip='10.'+str(ip_index)+'.199.1'
            self.create_sub_interfaces(interface_ip,nexthop_ip,i,i)
            ip_index=ip_index+1
            time.sleep(5)
        self.step.genStep("Add the same interfaces in wanem so that nexthop is reachable")
        ip_index_2=80
        self.wanemsession = createWanemCliSession()
        for j in self.label_ids:
            nexthop_ip_1 = '10.' + str(ip_index_2) + '.199.1'
            interface_name='eth1.'+str(j)
            self.create_wanem_interface(interface_name,j,nexthop_ip_1)
            ip_index_2 = ip_index_2 + 1
            time.sleep(2)

        time.sleep(80)
        self.step.genStep("Creating and Applying Bio")
        self.label_id_list=self.label_ids
        wanLables = self.gmsrest.getWANLabels()
        self.label_id_list.append(wanLables['INET1'])
        self.bio_detail = {"name": self.overlay_name,
                           "match": {
                               "overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % self.overlay_name},
                           "wanPorts": {"primary": ["1"], "backup": ["2"]},
                           "boostTraffic": False,
                           "overlayFallbackOption": "3",
                           "trafficClass": "1",
                           "lanDscp": "trust-lan",
                           "wanDscp": "trust-lan",
                           "internetPolicy": {"policyList": ["local_breakout"],
                                              "localBreakout": {"primary": self.label_id_list, "backup": []}}}

        self.createBIO(self.bio_detail)
        time.sleep(100)
        self.applyBIO(BIO=self.overlay_name,sps=self.sps)

        self.step.genStep("Send Traffic and checking correct path")
        self.tgs_1 = createSpecificTgInfos(self.tga2['name'], 'full')
        self.tga2_session={}
        for i in self.tgs_1:
            if i['name'] == self.tga2['name']:
                self.tga2_session = i
        self.tga2_session['tgsess'].execute("route add default gw %s" %(self.testbed_details.testbed['parameters']['ecva_lan2_ip']))
        self.addpolicyroute(sp=self.sp1, spsession=self.spsessions_1, tunnel=self.pt_name, map="map1")
        self.step.genStep("Reset flows before sending Traffic")
        self.spsessions_1.execute("active-flows reset-all")
        self.step.genStep(("Send Traffic,ssh from tga to " + lab_credentials.get('ip_0385')))
        self.tga2_session['tgsess'].execute(("nohup ping " + lab_credentials.get('ip_0385') + " -f -s 1400 &"))
        self.step.genStep("Expected flow")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.pt_name
             }
        ]
        self.step.genStep("Verifying flows")
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=(lab_credentials.get('ip_0385')), sp=self.sp1, port='0',multiple_details=True, expected_flow_details=expected_flow_details))
        self.tga2_session['tgsess'].execute("pkill ping")
        self.step.genStep("Verify Reboot Status and CPU Usages")
        self.step.genStep("verify cpu usage using mpstat command and check idle cpu usage")

        applianceCliToShell(self.spsession['autovrf-ecva'])
        top = self.spsession['autovrf-ecva'].execute("mpstat -P ALL 2 3 | awk '{print $12}'")
        applianceShellToCli(self.spsession['autovrf-ecva'])
        x = re.findall(r'\d+\.\d+', top)
        for i in x:
            if float(i) < 10:
                raise Exception("CPU usage exceeded 90 % in one of the cpu")

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.removeBIO()
            appliancePostBySp(RestURL.DEPLOYMENT, self.deployment_data_b, self.sp1)
            time.sleep(30)
            self.wanemsession = createWanemCliSession()
            for i in self.label_ids:
                interface_name='eth1.'+str(i)
                self.step.genInfo('ip link delete %s' % (interface_name))
                self.wanemsession.execute('ip link delete %s' % (interface_name))
            time.sleep(30)
            self.step.genStep("Delete all the labels as a teardown process")
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS,self.interface_label_data)
            self.wanemsession.close()
            self.tgs = createSpecificTgInfos(self.tga2['name'], 'full')
            self.tga2_session = {}
            for i in self.tgs_1:
                if i['name'] == self.tga2['name']:
                    self.tga2_session = i
            self.tga2_session['tgsess'].execute("pkill ping")
            self.tga2_session['tgsess'].close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def create_sub_interfaces(self,sub_int_ip,sub_int_nexthop,sub_int_vlan,sub_int_label,):
        self.step.genStep(f"Add sub interface to wan0 with ip:{sub_int_ip} ,Nexthop : {sub_int_nexthop} with Label id {sub_int_label}")
        self.spsessions_1.execute("system router rtr3 ip %s /24 nexthop %s vlan %s" % (sub_int_ip, sub_int_nexthop,sub_int_vlan))
        self.spsessions_1.execute("system router rtr3 ip %s label %s" % (sub_int_ip,sub_int_label))
        self.spsessions_1.execute("system router rtr3 ip %s outbound-max-bw 4000" % (sub_int_ip))

    def create_wanem_interface(self,interface_name,vlan_id,nexthop_ip_1):
        self.step.genInfo("ip link add link eth1 name %s type vlan id %s" %(interface_name,vlan_id))
        self.wanemsession.execute("ip link add link eth1 name %s type vlan id %s" %(interface_name,vlan_id))
        self.wanemsession.execute("ip addr add %s/24 dev %s" %(nexthop_ip_1,interface_name))
        self.wanemsession.execute("ip link set dev %s up" % (interface_name))

    def addpolicyroute(self, sp=None, spsession=None, tunnel="", map="map1"):
        self.step.genStep("Add policy route for tunnels.")
        spsession.execute("en")
        spsession.execute("no cli session paging enable")
        spsession.execute("no route-map map1 10")
        spsession.execute("write mem")
        response = spsession.execute("show tunnel brief")
        assert_true(tunnel in response, "Expected Tunnel not found")
        pattern = 'Tunnel ' + tunnel + r'.*'
        tun_name = re.search(pattern, response).group()
        tun_id = ((tun_name.split(" ")[1]).split("(")[1]).split(")")[0]
        policyroute_data = {
            "options": {
                "merge": "true",
                "activeMap": map,
                "templateApply": "false"
              },
              "data": {
                map: {
                  "self": map,
                  "prio": {
                    "10": {
                      "self": 10,
                      "comment": "",
                      "gms_marked": "false",
                      "match": {
                        "0": {
                          "self": 0,
                          "acl": ""
                        }
                      },
                      "set": {
                        "0": {
                          "self": 0,
                          "auto_ena": "false",
                          "auto_mod": "default",
                          "auto_overlay": 0,
                          "auto_prefif": "none",
                          "down_action": "pass-through",
                          "drop_ena": "false",
                          "passthru_ena": "false",
                          "passthru_shape_ena": "true",
                          "peer": "",
                          "tun_pri": tun_id
                        }
                      }
                    }
                  }
                }
              }
            }
        appliancePostBySp(RestURL.ROUTE_MAPS, policyroute_data, sp)