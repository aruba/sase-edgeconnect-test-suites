import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.gms_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import json

class SystemVxoaSystemTestAutomationTemp(SystemVxoaVRFTemp,FlowsHelpers):
    """
    system test automation template to configure common vrf,bio's,acl,sec policy methods
    1. add and enable  vrf
    2. Add multiple segments
    3. Disable Vrf
    4. Delete multiple segments's
    5. Get segments and update security policies
    8. Enable end to end ZBF (required for vrf builds)
    9. Update deployment profile with vrf and restore configuration

    Requirment: To scale max supported numbers
    VRF's- 128
    Acl-500
    BIO's-7
    DNAT entries- 2000
    Security policies- 6000(9.x),600(8.x)
    Inbound port forwarding-100

    Max supported interfaces in appliance and TG are 127, so configuration is done in waterflow method.
    1. First 25 vlan interface configured in tga1 and next 25 on tga2 so on.. upto 127 interface, each vlan interface assigned for each vrf
    2. ACL entry flows of first 25 vlan interfaces is directed via overlay1 and next 25 on overlay2 so on..upto 127 interface
    3. security policies are added as follow-((n*2)-1)*n where n is no of vrf's
    4. For inbound port forwarding vlan interfaces are configured in wanem and appliance wan side

Note: MAX No of vrf's that can be tested on appliance is 40 as many interfaces are reserevd by default (refer- vxoa-59321)

    author: srajappa
    """

    # def init(self):
    #     self.vrf_count = 10

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.vrf_count= int(os.environ["VRF_COUNT"])
        logger.info(self.vrf_count)
        #self.vrf_count = 10
        self.segments_list=["vrf"+str(x) for x in range(1,self.vrf_count+1)]
        self.sub_interfces=[["lan0."+str(x) for x in range(1,26)],["lan1."+str(x) for x in range(1,26)],["lan2."+str(x) for x in range(1,26)],["lan3."+str(x) for x in range(1,26)],["lan4."+str(x) for x in range(1,26)],["lan5."+str(x) for x in range(1,4)]]
        self.tg_sub_interfces = [["eth1." + str(x) for x in range(1, 26)], ["eth1." + str(x) for x in range(26, 51)],
                            ["eth1." + str(x) for x in range(51, 76)], ["eth1." + str(x) for x in range(76, 101)],
                            ["eth1." + str(x) for x in range(101, 126)], ["eth1." + str(x) for x in range(126, 129)]]
        self.ecva_subnets=[(lab_credentials.get('ip_2058')),(lab_credentials.get('ip_2059'))]
        self.ecvb_subnets=[(lab_credentials.get('ip_2063')),(lab_credentials.get('ip_2064'))]
        self.wanem_subnets = [(lab_credentials.get('ip_2060')), (lab_credentials.get('ip_2062'))]
        self.zone_list = ["zone" + str(x) for x in range(1, self.vrf_count + 1)]
        self.gmsrest= GmsRest()
        self.sp1 = ApMgmGlobals.getApplianceByIndex(self.drive_data['appliance'][0])
        self.sp1_ses=ApplianceSession(self.sp1)
        self.sp2 = ApMgmGlobals.getApplianceByIndex(self.drive_data['appliance'][1])
        self.sp2_ses = ApplianceSession(self.sp2)
        self.spsessions=[self.sp1_ses,self.sp2_ses]
        self.sps=[self.sp1,self.sp2]
        self.sps_name = self.drive_data['appliance']
        self.netpk1 = self.gmsrest.getAppliancesNepk(self.sp1['name'])
        self.netpk2 = self.gmsrest.getAppliancesNepk(self.sp2['name'])
        self.nepks=[self.netpk1,self.netpk2]
        self.tga_ses = []
        self.tgb_ses=[]
        self.wanem_ses=createWanemCliSession(0)
        self.overlays1=["overlay"+str(x) for x in range(1,8)]
        logger.info(self.vrf_count)
        if self.vrf_count<=25:
            self.tg_sub_interface_list=self.tg_sub_interfces[:1]
            self.ec_sub_interface_list=self.sub_interfces[:1]
            self.tgas=self.drive_data['tga'][:1]
            self.tgbs = self.drive_data['tgb'][:1]
            self.overlays=self.overlays1[:1]
            logger.info(self.tgas)
        elif self.vrf_count<=50:
            self.tg_sub_interface_list=self.tg_sub_interfces[:2]
            self.ec_sub_interface_list=self.sub_interfces[:2]
            self.tgas=self.drive_data['tga'][:2]
            self.tgbs = self.drive_data['tgb'][:2]
            self.overlays = self.overlays1[:2]
        elif self.vrf_count <=75:
            self.tg_sub_interface_list=self.tg_sub_interfces[:3]
            self.ec_sub_interface_list=self.sub_interfces[:3]
            self.tgas=self.drive_data['tga'][:3]
            self.tgbs = self.drive_data['tgb'][:3]
            self.overlays = self.overlays1[:3]
        elif self.vrf_count<=100:
            self.tg_sub_interface_list=self.tg_sub_interfces[:4]
            self.ec_sub_interface_list=self.sub_interfces[:4]
            self.tgas=self.drive_data['tga'][:4]
            self.tgbs = self.drive_data['tgb'][:4]
            self.overlays = self.overlays1[:4]
        elif self.vrf_count<=125:
            self.tg_sub_interface_list=self.tg_sub_interfces[:5]
            self.ec_sub_interface_list=self.sub_interfces[:5]
            self.tgas=self.drive_data['tga'][:5]
            self.tgbs = self.drive_data['tgb'][:5]
            self.overlays = self.overlays1[:5]
        else:
            self.tg_sub_interface_list=self.tg_sub_interfces
            self.ec_sub_interface_list=self.sub_interfces
            self.tgas=self.drive_data['tga']
            self.tgbs = self.drive_data['tgb']
            self.overlays = self.overlays1

        for tg in self.tgas:
            ses = createSpecificTgInfos([tg])
            self.tga_ses.append(ses[0]['tgsess'])
        for tg in self.tgbs:
            ses = createSpecificTgInfos([tg])
            self.tgb_ses.append(ses[0]['tgsess'])

        self.all_src_sess = []
        self.all_dst_sess = []
        self.all_src_sess.extend(self.tga_ses)
        self.all_dst_sess.extend(self.tgb_ses)

        self.ecva_sub_ip = self.get_usable_ip_list(self.ecva_subnets)
        self.ecvb_sub_ip = self.get_usable_ip_list(self.ecvb_subnets)
        self.wanem_sub_ip=self.get_usable_ip_list(self.wanem_subnets)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecva_deployment.json") as f:
            data=f.read()
        self.eca_dep_data = json.loads(data)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecvb_deployment.json") as f:
            data=f.read()
        self.ecb_dep_data= json.loads(data)
        self.vrf_id_list = {}
        self.vrf_zone_id={}
        self.spsessions2 = [ApplianceSession(x) for x in self.sps]
        self.beyond900 = compareApplianceVersion(self.spsessions2[0], '9.0.0')
        self.init()
        #self.tgs = createAllTgInfos()

    def get_usable_ip_list(self,lst1):
        """Get list of usable ip's with /30 subnets, where every alternative ip's can be assigned to TG and EC subinterfaces
        eg: first ip in the list assigned to tg subinterface eth1:1  and second ip is assigned to EC subinterfacelan0.1 and 3rd and 4th for next sub tg and ec sub interface and so on"""
        self.step.genStep("Fetching Usable IP's with /30 subnet")
        app_list = []
        for i in lst1:
            ##self.step.genInfo(i)
            start = 0
            while start <= 255:
                app_list.append(i[:-1]+str(start+1))
                app_list.append(i[:-1] + str(start + 2))
                start=start+4
        ##self.step.genInfo(app_list)
        return app_list

    def config_intra_tg_routes(self,tg_sub_interfaces,ecva_sub_ip,ecvb_sub_ip,tgs):
        self.step.genStep("Adding links and static routes in TG's")
        pointer = 0
        vlan = 1
        for count, i in enumerate(tg_sub_interfaces):
            for j in i:
                subnet = str(int(ecva_sub_ip[pointer].split(".")[-1]) - 1)
                first_oct = ".".join(ecva_sub_ip[pointer].split(".")[:3])
                subnet1 = str(int(ecvb_sub_ip[pointer].split(".")[-1]) - 1)
                first_oct1 = ".".join(ecvb_sub_ip[pointer].split(".")[:3])
                cmd="ip link add link eth1 name %s type vlan id %s"%(j,str(vlan))
                self.step.genStep(cmd)
                tgs[count].execute(cmd)
                cmd1=(" ifconfig %s %s netmask 255.255.255.252")%(j,ecva_sub_ip[pointer])
                self.step.genStep(cmd1)
                tgs[count].execute(cmd1)
                cmd2="ip route add %s.%s/30 dev %s"%(first_oct,subnet,j)
                self.step.genStep(cmd2)
                tgs[count].execute(cmd2)
                cmd3="ip route add %s.%s/30 via %s dev %s"%(first_oct1,subnet1,ecva_sub_ip[pointer + 1],j)
                self.step.genStep(cmd3)
                tgs[count].execute(cmd3)
                pointer = pointer + 2
                vlan = vlan + 1

    def config_tg_int(self,tg_sub_interfaces,ecva_sub_ip,tgs,action="add"):
        self.step.genStep("Add/Del vlan interfaces in TG's")
        pointer = 0
        vlan = 1
        for count, i in enumerate(tg_sub_interfaces):
            for j in i:
                if action=="add":
                    cmd="ip link add link eth1 name %s type vlan id %s"%(j,str(vlan))
                    cmd1 = (" ifconfig %s %s netmask 255.255.255.252") % (j, ecva_sub_ip[pointer])
                elif action=="del":
                    cmd="ip link del link eth1 name %s type vlan id %s"%(j,str(vlan))
                    cmd1 = (" ifconfig %s %s netmask 255.255.255.252") % (j, ecva_sub_ip[pointer])
                self.step.genStep(cmd)
                tgs[count].execute(cmd)
                self.step.genStep(cmd1)
                tgs[count].execute(cmd1)
                pointer = pointer + 2
                vlan = vlan + 1


    def send_ping_or_tcp_or_udp(self,src_ip=None,dst_ip=None,tga=None,tgb=None,proto=None,dst_port=None,src_port=None):
        self.step.genStep("Send ping/tcp/udp traffic")
        if proto=="tcp":
            cmd1 = "iperf -s -p %s &" % ( dst_port )
            self.step.genStep(cmd1)
            tgb.execute(cmd1)
            time.sleep(5)
            cmd = "iperf -c %s -p %s -B %s:%s -t 1500 &"%(dst_ip, dst_port, src_ip, src_port)
            self.step.genStep(cmd)
            tga.execute(cmd)
        elif proto=="udp":
            cmd1 = "iperf -s -u -p %s &" % ( dst_port )
            self.step.genStep(cmd1)
            tgb.execute(cmd1)
            time.sleep(5)
            cmd = "iperf -c %s -u -p %s -B %s:%s -t 1500 &" % (dst_ip, dst_port, src_ip, src_port)
            tga.execute(cmd)
            self.step.genStep(cmd)
        elif proto=="icmp":
            cmd="ping %s &"%(dst_ip)
            tga.execute(cmd)
            self.step.genStep(cmd)


    def get_all_segment_id(self):
        "Get segment id's of all vrf's created and return a dict with key as segment name and value as id"
        self.step.genStep("Fetching All segment id data")
        lst={}
        segments = getGmsRestSession(GmsRestURL.VRF_SEGMENTS)
        for key,val in list(segments.items()):
            lst[val['name']]=str(key)
        ##self.step.genInfo(lst)
        return lst


    def get_app_seg_list(self,sp):
        self.step.genStep("Fetching All segment list in Appliance CLI")
        out=sp.execute("show segment names")
        ##self.step.genInfo(out)
        seg=out.split("\n")
        count=0
        for i in seg:
            line = i.split()
            if line[0].isdigit():
                count = count + 1
        return count

    def delete_vrf_segments(self, seg_id="all", del_default=False):
        self.step.genStep("Deleting existing VRF segments")
        if seg_id == "all":
            segments = self.get_segments(detail=False)
            if del_default is False:  # this is for not deleting default segment
                for seg in segments:
                    if seg != "0":
                        #tail_url = GmsRestURL.VRF_SEGMENTS + "/" + seg
                        tail_url = GmsRestURL.VRF_SEGMENTS + "?id=" + seg
                        deleteGmsRestSession(tail_url)
            else:
                for seg in segments:
                    #tail_url = GmsRestURL.VRF_SEGMENTS + "/" + seg
                    tail_url = GmsRestURL.VRF_SEGMENTS + "?id=" + seg
                    deleteGmsRestSession(tail_url)
        else:
            #tail_url = GmsRestURL.VRF_SEGMENTS + "/" + str(seg_id)
            tail_url = GmsRestURL.VRF_SEGMENTS + "?id=" + str(seg_id)
            deleteGmsRestSession(tail_url)
        ##self.step.genInfo("Waiting for VRF settings to get pushed to all appliances")
        time.sleep(90)  # waiting for vrf setting to get push to all appliances from orchestrator
        ##self.step.genInfo("Existing VRF segments deleted")


    def createBIO_vrf_scale(self, BIOdetail=None,name=None,acl_type=None,fallback=None):
        self.step.genStep("Creating overlays")
        if fallback==None:
            fallback="3"
        acl = "Overlay_" + name
        if acl_type==None:
            overlay_acl="overlayAcl"
            value_acl = """{\"data\":{\"""" + acl + """\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"""
        else:
            overlay_acl="acl"
            value_acl =acl_type
        if BIOdetail is None:
            BIOdetail = {"name":name,"topology":{"topologyType":1,"hubs":[],"useRegions":False,"externalHubs":[]},"match":{overlay_acl:value_acl},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":["1","6","2","7"],"backup":["3"],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","tunnelUsagePolicy":{},"boostTraffic":False,"overlayFallbackOption":fallback,"lanDscp":"trust-lan","wanDscp":"be","internetPolicy":{"policyList":["backhaul_via_overlay"],"localBreakout":{"primary":["6","2"],"backup":["3"]}},"zoneId":0}

        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        #logger.info(BIOdetail)
        postGmsRestSession(tail_url="gms/overlays/config", post_data=BIOdetail)
        ##self.step.genInfo("Overlays created")


    def get_zone_id_vrf(self):
        self.step.genStep("Fetching All vrf zone id's")
        vrf_zone_map = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
        ##self.step.genInfo(vrf_zone_map)
        return vrf_zone_map

    def ping_iperf_abort(self,src_tg=None):
        """
        Kill all ping
        """
        self.step.genStep("Abort ping and iperf traffic in tg")
        src_tg.execute("pkill ping")
        src_tg.execute("pkill iperf")



    def GetFlowWithVrfId1(self,netpk=None,src=None,dst=None,protocol=None,port=None,vrf1=None,vrf2=None,dscp="any",zone1=None,zone2=None,port1=None,port2=None,uptime=None):
        #get specific flow details with sequence id and flow id
        self.step.genStep("Fetching Flow with src and dst ip")
        if uptime==None:
            uptime="last5m"
        if vrf1 and port:
            #self.url="flow/"+netpk+"/q?ip1="+src+"&&&ip2="+dst+"&&port2="+port+"&ipEitherFlag=true&portEitherFlag=true&vrf1="+str(vrf1)+"&vrf2="+str(vrf2)+"&&&&protocol="+protocol+"&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
            self.url="flow?nePk="+netpk+"&ip1="+src+"&&&ip2="+dst+"&&port2="+port+"&ipEitherFlag=true&portEitherFlag=true&vrf1="+str(vrf1)+"&vrf2="+str(vrf2)+"&&&&protocol="+protocol+"&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
        elif vrf1 and zone1:
            #self.url=self.url="flow/"+netpk+"/q?ip1="+src+"&&&ip2="+dst+"&&&ipEitherFlag=true&portEitherFlag=true&vrf1="+str(vrf1)+"&vrf2="+str(vrf2)+"&&&&protocol="+protocol+"&&dscp=any&&&&zone1="+str(zone1)+"&zone2="+str(zone2)+"&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
            self.url="flow?nePk="+netpk+"&ip1="+src+"&&&ip2="+dst+"&&&ipEitherFlag=true&portEitherFlag=true&vrf1="+str(vrf1)+"&vrf2="+str(vrf2)+"&&&&protocol="+protocol+"&&dscp=any&&&&zone1="+str(zone1)+"&zone2="+str(zone2)+"&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
        elif vrf1:
            #self.url="flow/"+netpk+"/q?ip1="+src+"&&&ip2="+dst+"&&&ipEitherFlag=true&portEitherFlag=true&vrf1="+str(vrf1)+"&vrf2="+str(vrf2)+"&&&&protocol="+protocol+"&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
            self.url="flow?nePk="+netpk+"&ip1="+src+"&&&ip2="+dst+"&&&ipEitherFlag=true&portEitherFlag=true&vrf1="+str(vrf1)+"&vrf2="+str(vrf2)+"&&&&protocol="+protocol+"&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
        elif port1 and port2:
            #self.url = "flow/" + netpk + "/q?ip1=" + src + "&&port1="+port1+"&ip2=" + dst + "&&port2="+port2+"&ipEitherFlag=true&portEitherFlag=true&&&&&&protocol=" + protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
            self.url = "flow?nePk=" + netpk + "&ip1=" + src + "&&port1="+port1+"&ip2=" + dst + "&&port2="+port2+"&ipEitherFlag=true&portEitherFlag=true&&&&&&protocol=" + protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
        else:
            #self.url="flow/"+netpk+"/q?ip1="+src+"&&&ip2="+dst+"&&&ipEitherFlag=true&portEitherFlag=true&&&&&&protocol="+protocol+"&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
            self.url="flow?nePk="+netpk+"&ip1="+src+"&&&ip2="+dst+"&&&ipEitherFlag=true&portEitherFlag=true&&&&&&protocol="+protocol+"&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
        self.step.genStep(self.url)
        self.af1 = getGmsRestSession(self.url)
        ##self.step.genInfo(self.af1)
        fl_lst=[x for x in self.af1["flows"] if src and dst in x]
        ##self.step.genInfo(fl_lst)
        if len(fl_lst)>=1:
            for i in fl_lst:
                if dst in i:
                    id=i[0]
                    seq=i[1]
                    break
                else:
                    return False
            #self.getflowurl = "flow/flowDetails2/" + netpk + "/q?id=" + str(id) + "&seq=" + str(seq)
            self.getflowurl = "flow/flowDetails2?nePk=" + netpk + "&id=" + str(id) + "&seq=" + str(seq)
            self.af2 = getGmsRestSession(self.getflowurl)
            ##self.step.genInfo(self.af2)
            return self.af2
        else:
            ##self.step.genInfo("Flow not found")
            return False

    def get_overlay_id(self, overlay):
        #get overlay id
        self.step.genStep("Fetching Overlay id of overlay:"+overlay)
        self.ol_id = getGmsRestSession(GmsRestURL.OVERLAYS_CONFIG)
        id = ""
        for i in self.ol_id:
            ##self.step.genInfo(i)
            if i['name'] == overlay:
                id = i['id']
                return id
            else:
                continue
        if id == None:
            return False

    def config_sp_vrf(self,sub_interfces,ecv_sub_ip,sp,add_zone=None):
        self.step.genStep("Configuring vlan interface in EC deployment page")
        self.output = applianceGetBySp(RestURL.DEPLOYMENT,sp)
        pointer = 1
        vlan = 1
        for j in sub_interfces:
            for rtr,i in enumerate(self.output["modeIfs"]):
                    for count,itm in enumerate(range(len(j))):
                        if vlan <= self.vrf_count and j[0][:4] == i['ifName']:
                            #logger.info(int(self.vrf_id_list["vrf" + str(vlan)]))
                            if add_zone=="yes":
                                zone_id_map= self.vrf_zone_id[str(self.vrf_id_list["vrf" + str(vlan)])]
                                zone_id = [v['id'] for k, v in list(zone_id_map.items()) if v["name"] == 'zone'+str(vlan)][0]
                            else:
                                zone_id=self.vrf_zone_id[str(self.vrf_id_list["vrf"+str(vlan)])]["0"]["id"]
                            #logger.info(self.vrf_zone_id[str(self.vrf_id_list["vrf"+str(vlan)])]["0"]["id"])
                            new={'comment': '', 'harden': 0, 'zone': zone_id, 'maxBW': {}, 'wanNexthop': ('0.0.0.0'), 'ip': ecv_sub_ip[pointer], 'mask': 30, 'lanSide': True, 'wanSide': False, 'vrf': int(self.vrf_id_list["vrf"+str(vlan)]), 'behindNAT': 'none', 'dhcp': False,'label': '','vlan':vlan}
                            self.output["modeIfs"][rtr]["applianceIPs"].append(new)
                            vlan = vlan + 1
                            pointer = pointer + 2
                        else:
                            continue
        ##self.step.genInfo(self.output)
        appliancePostBySp(RestURL.DEPLOYMENT, self.output,sp)
        self.output1 = applianceGetBySp(RestURL.DEPLOYMENT,sp)
        self.step.genStep("Deployment data after configuring vlan interfaces")
        ##self.step.genInfo(self.output1)

    def del_acl(self):
        ##self.step.genInfo("Fetching Acl's")
        url="acls/"
        output1 = applianceGetBySp(url,self.sp1)
        output2 = applianceGetBySp(url, self.sp2)
        ##self.step.genInfo(output1)
        ##self.step.genInfo(output2)
        if len(output1)>=1:
            for key,val in list(output1.items()):
                tail_url=url+key
                ##self.step.genInfo("deleting acl : "+key)
                applianceRestDeleteBySp(tail_url, self.sp1)
        if len(output2)>=1:
            for key,val in list(output1.items()):
                tail_url=url+key
                ##self.step.genInfo("deleting acl : " + key)
                applianceRestDeleteBySp(tail_url, self.sp2)

    def configureAddressGroup(self, name=None, data=None, bulk=False, includedIps=None, excludedIps=None, includedGroups=None):
        """
        Configure address group

        :param name: name of address group. ex: AG1
        :type name: str
        :param includedIps: list of ip address to include. ex: ["<redacted-ip>/24"]
        :type includedIps: list
        :param excludedIps: list of ip address to exclude. ex: ["<redacted-ip>/24"]
        :type excludedIps:list
        :param IncludedGroups: list of address group to include. ex: ["AG1"]
        :type IncludedGroups:list
        """
        self.step.genInfo("Configure address group")
        if not data:
            data = {"name": name,
                    "type": "AG",
                    "rules":[{"includedIPs": includedIps,
                              "excludedIPs": excludedIps,
                              "includedGroups": includedGroups,
                              "comment":"Added by automation for scale testing"}]}
        if bulk:
            resp = postGmsRestSession(GmsRestURL.GMS_BULK_ADDRESS_GROUP_POST, data)
        else:
            resp = postGmsRestSession(GmsRestURL.GMS_ADDRESS_GROUP_POST, data)
        time.sleep(10)
        return resp

    def configureBulkAddressGroup(self, total=10):
        src_add_grp_data = []
        dst_add_grp_data = []
        half = total//2
        if len(self.ecva_sub_ip) <= half:
            self.step.genWarning("Not enough ecva_sub_ip")
            assert_true(False)
        if len(self.ecvb_sub_ip) <= half:
            self.step.genWarning("Not enough ecvb_sub_ip")
            assert_true(False)
        ind=0
        for i in range(0, 126, 2):
            for j in range(4):
                data = dict()
                rule = dict()
                rule['includedIPs'] = [self.ecva_sub_ip[i]]
                rule['excludedIPs'] = []
                rule['includedGroups'] = []
                rule['comment'] = "Added src address group by automation for scale testing"
                data['name'] = "AG" + str(ind + 1)
                data['type'] = "AG"
                data['rules'] = [rule]
                src_add_grp_data.append(data)
                data1 = dict()
                rule1 = dict()
                rule1['includedIPs'] = [self.ecvb_sub_ip[i]]
                rule1['excludedIPs'] = [(lab_credentials.get('ip_0013'))]
                rule1['includedGroups'] = []
                rule1['comment'] = "Added dst address group by automation for scale testing"
                data1['name'] = "AG" + str(ind + 1 + half)
                data1['type'] = "AG"
                data1['rules'] = [rule1]
                dst_add_grp_data.append(data1)
                ind+=1
        src_add_grp_data.extend(dst_add_grp_data)
        resp = self.configureAddressGroup(data=src_add_grp_data, bulk=True)
        time.sleep(10)
        return resp

    def configureBulkServiceGroup(self, port_range, group=125):
        src_srv_grp = []
        ind = 1
        for j in port_range:
            for i in range(j, j + group):
                rule = dict()
                if j == 5001:
                    rule["comment"] = "Added tcp src service group automation"
                    rule["protocol"] = 'TCP'
                elif j == 6001:
                    rule["comment"] = "Added tcp dst service group automation"
                    rule["protocol"] = 'TCP'
                elif j == 2001:
                    rule["comment"] = "Added udp src service group automation"
                    rule["protocol"] = 'UDP'
                elif j == 3001:
                    rule["comment"] = "Added udp dst service group automation"
                    rule["protocol"] = 'UDP'
                else:
                    rule["comment"] = "Added service group by scale automation"
                    rule["protocol"] = 'TCP'
                rule["includedPorts"] = [str(i)]
                rule["excludedPorts"] = []
                rule["includedGroups"] = []
                rule["excludedGroups"] = []
                rule["icmpTypes"] = []
                data = {"name": "SG"+str(ind),
                        "type": "SG",
                        "rules": [rule]}
                ind += 1
                src_srv_grp.append(data)
        resp = postGmsRestSession(GmsRestURL.GMS_BULK_SERVICE_GROUP_POST, src_srv_grp)
        time.sleep(10)
        return resp

    def deleteAddressGroup(self, name=None):
        """
        Retrive address group

        :param name: name of address group. ex: AG1
        :type name: str
        """
        return deleteGmsRestSession(GmsRestURL.GMS_ADDRESS_GROUP_DELETE % name)

    def deleteServiceGroup(self, name=None):
        """
        Retrive service group

        :param name: name of service group. ex: SG1
        :type name: str
        """
        return deleteGmsRestSession(GmsRestURL.GMS_SERVICE_GROUP_DELETE % name)


    def config_sp_subint(self,sub_interfces,ecv_sub_ip,sp):
        self.step.genStep("Configuring Vlan interfaces in EC deployment page")
        self.output = applianceGetBySp(RestURL.DEPLOYMENT,sp)
        pointer = 1
        vlan = 1
        for j in sub_interfces:
            for rtr,i in enumerate(self.output["modeIfs"]):
                    for count,itm in enumerate(range(len(j))):
                        if vlan <= self.vrf_count and j[0][:4] == i['ifName']:
                            new={'comment': '', 'harden': 0, 'zone': 0, 'maxBW': {}, 'wanNexthop': ('0.0.0.0'), 'ip': ecv_sub_ip[pointer], 'mask': 30, 'lanSide': True, 'wanSide': False, 'vrf': 0, 'behindNAT': 'none', 'dhcp': False,'label': '','vlan':vlan}
                            self.output["modeIfs"][rtr]["applianceIPs"].append(new)
                            vlan = vlan + 1
                            pointer = pointer + 2
                        else:
                            continue
        #self.step.genInfo(self.output)
        appliancePostBySp(RestURL.DEPLOYMENT, self.output,sp)
        self.output1 = applianceGetBySp(RestURL.DEPLOYMENT,sp)
        #self.step.genInfo("data after deployment page update")
        #self.step.genInfo(self.output1)

    def reboot_appliances(self):
        self.step.genStep("reboot both ecva and ecvb")
        for spsession in self.spsessions:
            spsession.execute("write memory")
            spsession.execute("reboot")
        self.step.genInfo("Waiting 180s rebooting...")
        time.sleep(180)
        for i in range(10):
            try:
                self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
                self.spsessions = [ApplianceSession(x) for x in self.sps]
                break
            except Exception as e:
                self.step.genInfo("Exception:%s" % e)
                self.step.genInfo("Sleep 10s, try again.")
                time.sleep(10)
        if i == 10:
            raise Exception(e)

    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep("TearDown started")
            self.step.genStep("Abort traffic in tg's")
            for tg in self.tga_ses:
                self.ping_iperf_abort(src_tg=tg)
            for tg in self.tgb_ses:
                self.ping_iperf_abort(src_tg=tg)
            self.step.genStep("Delete vlan interfaces in tg's")
            self.config_tg_int(self.tg_sub_interface_list, self.ecva_sub_ip,self.tga_ses, action="del")
            self.config_tg_int(self.tg_sub_interface_list, self.ecvb_sub_ip,self.tgb_ses, action="del")
            self.step.genStep("Reset flows in appliances")
            self.spsessions[0].execute("active-flows reset-all")
            self.spsessions[1].execute("active-flows reset-all")
            self.delete_vrf_segments()
            self.disable_vrf()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.del_acl()
            self.step.genStep("Restore Deployment page configuration in EC")
            appliancePostBySp(RestURL.DEPLOYMENT, self.eca_dep_data, self.sp1)
            appliancePostBySp(RestURL.DEPLOYMENT, self.ecb_dep_data, self.sp2)
            self.after()
            self.step.genStep("Close all sessions")
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
            #logger.info("closing sp session done")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        # finally:
        #     pass



