import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp

pytestmark = [
    pytest.mark.cfd_TE791,
    pytest.mark.test_cfd_TE791_tc04
]
class TestCFDTE791TC04(SystemVxoaTemp, TestCase):
    """
    Jira ID: VXOA-60403
    CFD VXOA-60071/TE-791
    Verify IPF configuration with matching packets of same flow ingress and egress via same non-wan0 sub-interface(wan2.20) irrespective of route metric.
    features: port forwarding, IPF, vlan, sub interface
    author: Daneswari
    """
    def setUp(self):
        self.base_init()
        self.port = 9004
        self.wanemsession = createWanemCliSession()
        self.wan_interface = self.drive_data['wan_ifaces'][1]  #wan2
        self.wanem_eth_iface = self.drive_data['req_wanem_eth_ifaces'][1]  #eth4
        self.test_app = self.drive_data['req_app'][0]  #appc
        self.tgs = createSpecificTgInfos(self.drive_data['req_tg'], 'full')
        self.vlan = 150
        self.label = "LTE"

        frame_ip = self.tb_params['SP3_WAN2_IP'].split(".")
        frame_ip[2] = str(self.vlan)
        frame_ip[3] = "11"
        self.wan_vlan_ip = ".".join(frame_ip)

        frame_ip = self.tb_params['WANEM_DPIP4'].split(".")
        frame_ip[2] = str(self.vlan)
        frame_ip[3] = "21"
        self.wanem_vlan_ip = ".".join(frame_ip)

    def create_vlan_wanem(self):
        self.step.genStep("Configure the valn on wanme "+ self.wanem_eth_iface)
        #ip link add link eth4 name eth4.20 type vlan id 20
        self.wanemsession.execute("ip link add link %s name %s.%d type vlan id %d" % (self.wanem_eth_iface,self.wanem_eth_iface, self.vlan, self.vlan))
        #ifconfig eth4.20 <redacted-ip> netmask 255.255.255.0
        self.wanemsession.execute(("ifconfig %s.%d %s netmask 255.255.255.0") % (self.wanem_eth_iface,self.vlan,self.wanem_vlan_ip))
        self.wanemsession.execute("route -n")
        self.wanemsession.execute("ifconfig %s.%d"%(self.wanem_eth_iface, self.vlan))

    def del_vlan_wanem(self):
        self.step.genStep("delete valn on wanme " + self.wanem_eth_iface)
        #ip link del eth4.20
        self.wanemsession.execute("ip link del %s.%d"%(self.wanem_eth_iface, self.vlan))

    def create_vlan_wan_iface(self):
        self.step.genStep("Add sub interface on appliance wan")
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.org_dep_data = copy.deepcopy(dep_data)
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if self.wan_interface == dep_ifaces["ifName"]:
                dep_ifaces["applianceIPs"].append(dep_ifaces["applianceIPs"][0].copy())
                logging.info("ip.............%s......%s" % (self.wan_vlan_ip, dep_ifaces["applianceIPs"][-1]["ip"]))
                dep_ifaces["applianceIPs"][-1]["ip"] = self.wan_vlan_ip
                dep_ifaces["applianceIPs"][-1]["vlan"] = self.vlan
                dep_ifaces["applianceIPs"][-1]["harden"] = 2
                lablels = dep_data["sysConfig"]['ifLabels']["wan"]
                for ele in lablels:
                    if ele["name"] == self.label:
                        dep_ifaces["applianceIPs"][-1]["label"]  = ele["id"]
                dep_ifaces["applianceIPs"][-1]["wanNexthop"] = self.wanem_vlan_ip
                logging.info("Deployment data to post %s"%dep_data)
                appliancePostBySp(RestURL.DEPLOYMENT,dep_data, self.sps[2])
                logging.info("Added sub iface %s with ip %s" % (self.wan_interface,self.wanem_vlan_ip))

    def test_cfd_TE791_tc04(self):

        self.create_vlan_wanem()
        self.create_vlan_wan_iface()
        ##security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        #FW mode configured in create_vlan_wan_iface
        time.sleep(60)
        self.step.genStep("Configure the Inbound Port Forwarding Rule")
        self.spsession[self.test_app].execute('system dnat-rules add "%s/32,%s/32,0-65535,any,%s,0-65535,false,,%s,0"' % (self.wanem_vlan_ip,self.wan_vlan_ip,self.tb_params['TG2_DPIP'], self.wan_interface+"."+str(self.vlan)))
        self.spsession[self.test_app].execute('show system dnat-rules')
        self.step.genStep("Run traffic")
        self.tgs[0]['tgsess'].execute('nohup iperf -s -p %d &' % self.port)
        time.sleep(2)
        self.wanemsession.execute('nohup iperf -c %s -p %d -t 120 &' % (self.wan_vlan_ip, self.port))
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Passthrough_'+self.label+'_'+self.wan_interface+"."+str(self.vlan)
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'Passthrough_'+self.label+'_'+self.wan_interface+"."+str(self.vlan)
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Ingress interface',
             'value': self.wan_interface+"."+str(self.vlan)
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': 'lan0'
             }
        ]
        time.sleep(10)
        self.step.genStep("Verify traffic")
        assert_true(self.verifyFlowDetail(src_ip=self.wanem_vlan_ip, dst_ip=self.tb_params['TG2_DPIP'], sp=self.sps[2], port=str(self.port), multiple_details=True, expected_flow_details=expected_flow_details))

    def tearDown(self):
        logging.info("Deployment original data to post %s" % self.org_dep_data)
        self.step.genStep("Restore deployment page")
        self.del_vlan_wanem()
        appliancePostBySp(RestURL.DEPLOYMENT, self.org_dep_data, self.sps[2])
        # delete dnat rule added by preconfig
        self.step.genStep("clear dnat rules")
        self.spsession[self.test_app].execute('system dnat-rules delete')
        self.tgs[0]['tgsess'].execute('killall -9 iperf')
        self.wanemsession.execute('killall -9 iperf')