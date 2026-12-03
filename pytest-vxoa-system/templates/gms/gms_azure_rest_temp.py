from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import re
import os
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import json
import lab_credentials

class GmsAzureTemp(SystemVxoaVRFTemp, FlowsHelpers, object):
    """
    GMS-12930:Template file for azure vwan orchestration
    author: srajappa

    Pre-requisite: copy sqa-cal-key1.pem, sqa-ohio-key.pem, files of cal and ohio region to testsuite directory, copy id_rsa_167 public key file to both the TG's to access vm created in azure and add route in tg's for ping access
    """
    azure_base_url="https://management.azure.com/subscriptions/"
    def setUp(self):
        self.overlay = "Azure_overlay"
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        cwd = os.getcwd().split("/")
        full_path = "/".join(cwd[:len(cwd)])
        self.sqa1_key = full_path+"/testsuites/gms/gms_configuration/gms_azure_vwan/sqa1-cal-rsa-key.pem"
        self.sqa2_key = full_path+"/testsuites/gms/gms_configuration/gms_azure_vwan/sqa1-ohio-rsa-key.pem"
        os.system("chmod 400 "+full_path+"/testsuites/gms/gms_configuration/gms_azure_vwan/sqa1-cal-rsa-key.pem")
        os.system("chmod 400 "+full_path+"/testsuites/gms/gms_configuration/gms_azure_vwan/sqa1-ohio-rsa-key.pem")
        os.system("chmod 400 " + full_path + "/testsuites/gms/gms_configuration/gms_azure_vwan/sqa1-cal-ed25519.pem")
        os.system("chmod 400 " + full_path + "/testsuites/gms/gms_configuration/gms_azure_vwan/sqa1-ohio-ed25519.pem")
        self.tgs = createSpecificTgInfos(["sqa1_aws_tg1"], ssh_private_key=full_path+"/testsuites/gms/gms_configuration/gms_azure_vwan/sqa1-cal-ed25519.pem")
        self.tgs2 = createSpecificTgInfos(["sqa1_aws_tg2"], ssh_private_key=full_path+"/testsuites/gms/gms_configuration/gms_azure_vwan/sqa1-ohio-ed25519.pem")
        self.step.genStep("print tg info")
        self.tgses=[self.tgs[0],self.tgs2[0]]
        self.tg1_eth1_ip = self.tb_para['TG1_DPIP']
        self.tg2_eth1_ip = self.tb_para['TG2_DPIP']
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions1 = ApplianceSession(self.sps[0])
        self.spsessions2 = ApplianceSession(self.sps[1])
        self.rest = GmsRest()
        self.sp_name = [self.sps[0]['name'],self.sps[1]['name']]
        logger.info(self.sp_name)

        self.spsessions=[self.spsessions1,self.spsessions2]
        self.sp_rest=RestURL()
        self.beyond8310 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0374')))
        self.beyond9010 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0387')))
        self.netpk1 = self.rest.getAppliancesNepk(self.sp_name[0])
        self.netpk2 = self.rest.getAppliancesNepk(self.sp_name[1])
        logger.info(self.netpk1)
        self.netpk = [self.netpk1, self.netpk2]

    def Update_vrf_deployment(self,session,interface,vrf,vrf_zone_id=None):

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
        if vrf_zone_id==None:
            vrf_zone = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
            zone_id=vrf_zone[str(vrf)]["0"]["id"]
        else:
            zone_id=vrf_zone_id
        for i in json_data["modeIfs"]:
            if i["ifName"]==interface:
                #logger.info(i["applianceIPs"][0]["vrf"])
                for j in i["applianceIPs"]:
                    j["vrf"]=vrf
                    j["zone"] = zone_id
        #self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, session)

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))


    def add_gms_interface_label(self):
        data={
          "wan": {
            "1": {
              "name": "MPLS1",
              "active": True,
              "topology": 0
            },
            "2": {
              "name": "INET1",
              "active": True,
              "topology": 0
            },
            "3": {
              "name": "LTE",
              "active": True,
              "topology": 2
            },
            "6": {
              "name": "INET2",
              "active": True,
              "topology": 0
            },
            "7": {
              "name": "MPLS2",
              "active": True,
              "topology": 0
            }
          },
          "lan": {
            "4": {
              "name": "Voice",
              "active": True,
              "topology": 0
            },
            "5": {
              "name": "Data",
              "active": True,
              "topology": 0
            }
          }
        }
        postGmsRestSession(tail_url=GmsRestURL.GMS_INTERFACELABELS, post_data=data)



    def getAzureToken(self):
        # authorize with azure
        url = "https://login.windows.net/"+self.drive_data["tenant_id"][0]+"/oauth2/token"
        logger.info("Get token from azure Rest. URL:%s" % (url))
        #headers = {'Content-Type':'application/json'}
        headers = {'Content-Type': 'application/x-www-form-urlencoded'}
        post_data = ("resource=https%3A%2F%2Fmanagement.core.windows.net%2F&client_id="+self.drive_data["client_id"][0]+"&grant_type=client_credentials&client_secret="+self.drive_data["client_secret"][0]).encode('utf-8')
        #post_data=json.dumps(post_data).encode('utf-8')
        req = urllib.request.Request(url, post_data,headers)
        response = urllib.request.urlopen(req)
        if response:
            results = json.loads(response.read().decode())
            return results["access_token"]

    def getVpnSiteList(self):
        token = self.getAzureToken()
        url=GmsAzureTemp.azure_base_url + self.drive_data["subscription_id"][0] + "/resourceGroups/" +self.drive_data["resource_group_name"][0]+"/providers/Microsoft.Network/vpnSites?api-version=2021-08-01"
        headers = { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' }
        if token:
            req = urllib.request.Request(url,headers=headers)
            response = urllib.request.urlopen(req)
            results = json.loads(response.read().decode())
        else:
            results=None
        return results

    def getAzureVmInterfaceIp(self):
        #get interface ip of vm launched in Azure
        token = self.getAzureToken()
        url = GmsAzureTemp.azure_base_url + self.drive_data["subscription_id"][0] + "/resourceGroups/" +self.drive_data["resource_group_name"][0]  + "/providers/Microsoft.Network/networkInterfaces/" + self.drive_data["network_interface_name"][0] + "?api-version=2022-09-01"
        logger.info(url)
        headers = { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' }
        if token:
            req = urllib.request.Request(url,headers=headers)
            response = urllib.request.urlopen(req)
            results = json.loads(response.read().decode())
            private_ip= results["properties"]["ipConfigurations"][0]["properties"]["privateIPAddress"]
            return private_ip
        else:
            logger.info("fetching private_ip failed")

    def getAzureSubscription(self):
        #Get azure subscription details
        self.output = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AZURE_SUBSCRIPTION)
        return self.output

    def addAzureSubscription(self,subscription_id,tenant_id,client_id,client_secret,storage_account,storage_key,storage_url):
        #add subscription details of azure in orchestrator
        data={
             "subscriptionId":subscription_id,
             "tenantId":tenant_id,
             "clientId":client_id,
             "clientSecret":client_secret,
             "storageAccountName":storage_account,
            "storageAccountKey":storage_key,
             "blobUrlLocation":storage_url
            }
        self.output= postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AZURE_SUBSCRIPTION,data)
        return self.output


    def getVirtualWanInfo(self):
        #get virtual WAN created in azure
        url = GmsAzureTemp.azure_base_url + self.drive_data["subscription_id"][0] + "/resourceGroups/" + self.drive_data["resource_group_name"][0]  + "/providers/Microsoft.Network/virtualWans/" + self.drive_data["vwan_name"][0] + "?api-version=2019-12-01"
        token = self.getAzureToken()
        headers = { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' }
        if token:
            req = urllib.request.Request(url, headers=headers)
            response = urllib.request.urlopen(req)
            results = json.loads(response.read().decode())
            return results

    def GetGatewayInfo(self):
        #Get gateway info of vwan associated in azure
        url=GmsAzureTemp.azure_base_url+ self.drive_data["subscription_id"][0]+"/resourceGroups/"+self.drive_data["resource_group_name"][0]+"/providers/Microsoft.Network/vpnGateways?api-version=2018-07-01"

        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        if token:
            req = urllib.request.Request(url, headers=headers)
            response = urllib.request.urlopen(req)
            results = json.loads(response.read().decode())
            logger.info(results)
            gw_list=list()
            for hub in self.drive_data["virtual_hub"]:
                for gw in results["value"]:
                    if hub in gw["properties"]["virtualHub"]["id"]:
                        logger.info(gw["name"])
                        gw_list.append(gw["name"])
                    else:
                        continue
            return gw_list
        else:
            raise Exception("retrive azure token failed")


    def CreateVpnConnection(self):
        self.step.genStep("Get vpn site and hub information from azure")
        self.gateway = self.GetGatewayInfo()
        self.output = self.getVirtualWanInfo()
        hub_id = self.output["properties"]["virtualHubs"][0]["id"]
        vpn_id=[]
        for id in self.output["properties"]["vpnSites"]:
            vpn_site_name = re.search(r'(?<=/vpnSites/).*$', id["id"])
            vpn = vpn_site_name.group()
            vpn_id.append(vpn)
        vpn_id1=[]
        for i in vpn_id:
            ac=i[0:13]
            for j in self.sp_name:
                ec=j.replace("_", "-")
                if ac==ec:
                    vpn_id1.append(i)
                else:
                    continue
        hub_name = re.search(r'(?<=/virtualHubs/).*$', hub_id)
        logger.info(hub_name.group())
        self.step.genStep("create vpn connection")
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        #count=0
        for vpn in vpn_id1:
            url=GmsAzureTemp.azure_base_url+ self.drive_data["subscription_id"][0]+"/resourceGroups/"+self.drive_data["resource_group_name"][0]+"/providers/Microsoft.Network/vpnGateways/"+self.gateway[0]+"/vpnConnections/Connection-"+vpn+"?api-version=2022-09-01"
            self.step.genStep(url)
            hub=hub_name.group()
            vpn_name= "Connection-"+vpn
            data={
             "name": vpn_name,
             "id": "/subscriptions/" + self.drive_data["subscription_id"][0] + "/resourceGroups/" +
                    self.drive_data["resource_group_name"][0] + "/providers/Microsoft.Network/vpnGateways/" +
                    self.gateway[0] + "/vpnConnections/"+vpn_name,
             "type": "Microsoft.Network/vpnGateways/vpnConnections",
             "properties":
            {
             "routingConfiguration": {
             "associatedRouteTable": {
             "id": "/subscriptions/" + self.drive_data["subscription_id"][0] + "/resourceGroups/" +
                          self.drive_data["resource_group_name"][0] + "/providers/Microsoft.Network/virtualHubs/"+hub+"/hubRouteTables/defaultRouteTable"
            },
             "propagatedRouteTables": {
             "labels": [
             "default"
            ],
             "ids": [
             {
             "id": "/subscriptions/" + self.drive_data["subscription_id"][0] + "/resourceGroups/" +
                              self.drive_data["resource_group_name"][0] + "/providers/Microsoft.Network/virtualHubs/"+hub+"/hubRouteTables/defaultRouteTable"
            }
            ]
            }
            },
             "enableInternetSecurity": False,
             "remoteVpnSite": {
             "id": "/subscriptions/" + self.drive_data["subscription_id"][0] + "/resourceGroups/" +
                        self.drive_data["resource_group_name"][0] + "/providers/Microsoft.Network/vpnSites/"+vpn
            },
             "ingressBytesTransferred": 2500008,
             "egressBytesTransferred": 5001300,
             "connectionBandwidth": 10,
             "ipsecPolicies": [],
             "vpnConnectionProtocolType": "IKEv2",
             "enableBgp": True,
             "enableRateLimiting": False,
             "useLocalAzureIpAddress": False,
             "usePolicyBasedTrafficSelectors": False,
             "routingWeight": 0

            }
            }
            logger.info(data)
            data=json.dumps(data).encode('utf-8')
            req = urllib.request.Request(url, data, headers=headers)
            req.get_method = lambda: 'PUT'
            response = urllib.request.urlopen(req)
            results = json.loads(response.read().decode())
            #count=count+1
            logger.info(results)
            time.sleep(60)

    def DeleteVpnConnection(self,connections):
        #delete vpn connection associated to hubs under vwan's in azure portal
        for gw,con in list(connections.items()):
            url = GmsAzureTemp.azure_base_url + self.drive_data["subscription_id"][0] + "/resourceGroups/" + \
            self.drive_data["resource_group_name"][0] + "/providers/Microsoft.Network/vpnGateways/" + \
            gw + "/vpnConnections/"+con+"?api-version=2020-04-01"
            token = self.getAzureToken()
            headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
            if token:
                req = urllib.request.Request(url,headers=headers)
                req.get_method = lambda: 'DELETE'
                response = urllib.request.urlopen(req)

        return response

    def DeleteVpnSite(self):
        self.output = self.getVirtualWanInfo()
        vpn_id=[]
        for id in self.output["properties"]["vpnSites"]:
            vpn_site_name = re.search(r'(?<=/vpnSites/).*$', id["id"])
            vpn = vpn_site_name.group()
            vpn_id.append(vpn)
        vpn_id1=[]
        for i in vpn_id:
            ac=i[0:13]
            for j in self.sp_name:
                ec=j.replace("_", "-")
                if ac==ec:
                    vpn_id1.append(i)
                else:
                    continue
        return vpn_id1


    def GetFlowWithSequenceId(self, netpk=None,src=None,dst=None,protocol=None,port=None,key=None,val=None):
        #get specific flow details with sequence id and flow id
        if port is not None:
            self.url="flow?nePk="+netpk+"&ip1="+src+"&ip2="+dst+"&&port2="+str(port)+"&ipEitherFlag=true&portEitherFlag=true&&&protocol="+protocol+"&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime=last5m&bytes=total&duration=any&"
        else:
            self.url="flow?nePk="+netpk+"&ip1="+src+"&ip2="+dst+"&ipEitherFlag=true&portEitherFlag=true&protocol="+protocol+"&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=anytime&bytes=total&duration=any&maxFlows=10000"
        self.af1 = getGmsRestSession(self.url)
        #logger.info(self.af1)
        for i in self.af1["flows"]:
            if dst in i:
                id=i[0]
                seq=i[1]
                break
            else:
                return False
        self.getflowurl="flow/flowDetails2?nePk="+netpk+"&id="+str(id)+"&seq="+str(seq)
        self.af2 = getGmsRestSession(self.getflowurl)
        #logger.info(self.af2)
        result=False
        for i in self.af2[0]["General"]['Route']:
            if key in i:
                if val in i[key]:
                    result=True
            else:
                continue
        return result

    def GetAzureVmUser(self):
        #get username of vm created in azure
        url=GmsAzureTemp.azure_base_url+ self.drive_data["subscription_id"][0]+"/resourceGroups/"+self.drive_data["resource_group_name"][0]+"/providers/Microsoft.Compute/virtualMachines/"+self.drive_data["vm_name"][0]+"?api-version=2019-12-01"
        token = self.getAzureToken()
        headers = { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' }
        if token:
            req = urllib.request.Request(url, headers=headers)
            response = urllib.request.urlopen(req)
            results = json.loads(response.read().decode())
            return results

    def GetVpnConnection(self):
        #get vpn connections created under resource group in azure portal
        self.gateway_list=self.GetGatewayInfo()
        self.vpn_connections={}
        for gw in self.gateway_list:
            url = GmsAzureTemp.azure_base_url + self.drive_data["subscription_id"][0] + "/resourceGroups/" + \
            self.drive_data["resource_group_name"][0] + "/providers/Microsoft.Network/vpnGateways/" + \
            gw + "?api-version=2020-04-01"
            token = self.getAzureToken()
            headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
            if token:
                req = urllib.request.Request(url, headers=headers)
                response = urllib.request.urlopen(req)
                results = json.loads(response.read().decode())
                self.vpn_connections[gw]=results["properties"]["connections"][0]["name"]
            else:
                raise Exception("azure retrieve token failed")

        return self.vpn_connections

    def SendPing(self,tg,dst):
        ping_cmd = "ping " + dst+"&"
        output = tg.execute("%s" % ping_cmd)


    def VerifyPing(self,tg,dst):
        ping_cmd = "ping -c 4 " + dst
        output = tg.execute("%s" % ping_cmd)
        logger.info(output)
        if "100% packet loss" not in output:
            logger.info("ping response success from ecv1 to workload vm")
            return True
        else:
            return False


    def SendIperf(self,server=None,client=None,server_ip=None,protocol=None,port=None):
        iperf_cmd = "iperf -s -p "+port+" -t 1000000 &"
        #logger.info(iperf_cmd)
        output = server.execute("%s" % iperf_cmd)
        #logger.info(output)
        if protocol=="tcp":
            iperf_client = "iperf -c " + server_ip + " -p "+port+" -t 1000000 &"
        elif protocol=="udp":
            iperf_client = "iperf -c " + server_ip +" -p "+port+" -t 1000000 -u &"
        #logger.info(iperf_client)
        client_output = client.execute("%s" % iperf_client)
        #logger.info(client_output)
        return (client_output)

    def GetThirPartyPassthroughTunnel(self,netpk):
        self.output=getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_PASSTHROUGH_TUNNELS %netpk)
        return self.output

    def GetThirdPartyAzureConfig(self):
        self.output = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AZURE_CONFIGURATION)
        return self.output

    def ChangeAdminDistance(self,sp=None,sub_shared=None,sub_shared_bgp=None,sub_shared_ospf=None):
        data={"ebgp": 20,"ibgp": 200,"local": 1,"ospf": 110,"sub_shared": sub_shared,"sub_shared_bgp": sub_shared_bgp,"sub_shared_ospf": sub_shared_ospf}
        self.output = appliancePostBySp(tail_url=RestURL.ADMIN_DISTANCE, data=data, sp=sp)
        appliancePostBySp(tail_url=RestURL.SAVE_CHANGES, data=None, sp=sp)
        return self.output

    def GetFlow(self, netpk=None,src=None,dst=None,protocol=None,port=None):
        if port is not None:
            #self.url = "flow?nePk=" + netpk + "&ip1=" + src + "&ip2=" + dst + "&&port2=" + str(port) + "&ipEitherFlag=true&portEitherFlag=true&&&protocol=" + protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime=last5m&bytes=total&duration=any&"
            self.url=   "flow?nePk="+netpk+"&ip1="+src+"&ip2="+dst+"&&port2="+str(port)+"&ipEitherFlag=true&portEitherFlag=true&&&protocol="+protocol+"&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime=last5m&bytes=total&duration=any&maxFlows=10000"
        else:
            self.url = "flow?nePk=" + netpk + "&ip1=" + src + "&ip2=" + dst + "&ipEitherFlag=true&portEitherFlag=true&protocol=" + protocol + "&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=anytime&bytes=total&duration=any&maxFlows=10000"
        self.af1 = getGmsRestSession(self.url)
        logger.info(self.af1)
        for i in self.af1["flows"]:
            if dst in i:
                id=i[0]
                seq=i[1]
                break
            else:
                return False

        self.getflowurl="flow/flowDetails2?nePk="+netpk+"&id="+str(id)+"&seq="+str(seq)

        self.af2 = getGmsRestSession(self.getflowurl)
        logger.info(self.af2)
        return self.af2

    def get_overlay_id(self, overlay):
        #get overlay id
        self.id = getGmsRestSession(GmsRestURL.OVERLAYS_CONFIG)
        id = ""
        for i in self.id:
            if i['name'] == overlay:
                id = i['id']
                return id
            else:
                continue
        if id == None:
            return False

    def Verify_Thirdparty_Tunnel(self):
        status = False
        for ap in self.netpk:
            logger.info(GmsRestURL.THIRDPARTYSERVICES_AZURE_STATUS % ap)
            self.status = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AZURE_STATUS % ap)
            logger.info("Expected: " + 'Up' + ", Actual:" + self.status[0]['connectionStatus'])
            self.assertEqual(self.status[0]['connectionStatus'], 'Up')
            self.output = self.GetThirPartyPassthroughTunnel(ap)
            logger.info(self.output)
            status=False
            for key, val in list(self.output.items()):
                logger.info(key, val)
                if "ThirdParty_Azure" in self.output[key]["alias"] and "Active" in self.output[key]["operStatus"]:
                    status=True
                else:
                    continue
        return status

    def delete_vrf_segments(self, seg_id="all", del_default=False):
        self.step.genStep("Deleting existing VRF segments")
        if seg_id == "all":
            segments = self.get_segments(detail=False)
            if del_default is False:  # this is for not deleting default segment
                for seg in segments:
                    if seg != "0":
                        tail_url = GmsRestURL.VRF_SEGMENTS + "?id=" + seg
                        deleteGmsRestSession(tail_url)
            else:
                for seg in segments:
                    tail_url = GmsRestURL.VRF_SEGMENTS + "?id=" + seg
                    deleteGmsRestSession(tail_url)
        else:
            tail_url = GmsRestURL.VRF_SEGMENTS + "?id=" + str(seg_id)
            deleteGmsRestSession(tail_url)
        #self.step.genInfo("Waiting for VRF settings to get pushed to all appliances")
        time.sleep(90)  # waiting for vrf setting to get push to all appliances from orchestrator
        #self.step.genInfo("Existing VRF segments deleted")


    def createBIO_azure(self, BIOdetail=None,name=None,acl_type=None,fallback=None):
        self.step.genStep("Creating overlays")
        if fallback==None:
            fallback="1"
        acl = "Overlay_" + name
        if acl_type==None:
            overlay_acl="overlayAcl"
            value_acl = """{\"data\":{\"""" + acl + """\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"""
        else:
            overlay_acl="acl"
            value_acl =acl_type
        if BIOdetail is None:
            BIOdetail = {"name":name,"topology":{"topologyType":1,"hubs":[],"useRegions":False,"externalHubs":[]},"match":{overlay_acl:value_acl},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":["1","6","2","7"],"backup":["3"],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"4","tunnelUsagePolicy":{},"boostTraffic":False,"overlayFallbackOption":fallback,"lanDscp":"trust-lan","wanDscp":"be","internetPolicy":{"policyList":["local_breakout","backhaul_via_overlay"],"localBreakout":{"primary":["6","2"],"backup":["3"]}},"zoneId":0}

        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        logger.info(BIOdetail)
        postGmsRestSession(tail_url="gms/overlays/config", post_data=BIOdetail)
        #self.step.genInfo("Overlays created")


    def verify_vti(self,vti_pool):
        vti_count=0
        for ap in self.netpk:
            status = getGmsRestSession(GmsRestURL.VIRTUALIF_VTI % ap)
            for key, val in list(status.items()):
                if "ThirdParty_Azure" in val["tunnel"] and ".".join(vti_pool.split(".")[:3]) in val["ipaddr"]:
                    vti_count=vti_count+1

                else:
                    continue
        return vti_count

    def verify_bgp_state(self):
        nbr_count=0
        for ap in self.netpk:
            status = getGmsRestSession(GmsRestURL.BGPSTATE % ap)
            logger.info(status)
            for val in status["neighbor"]["neighborState"]:
                if val["peer_state_str"] == "Established":
                    nbr_count=nbr_count+1

                else:
                    continue
        return nbr_count

    def abortSendTrafficsByIperf(self,server_tg_infos=None, client_tg_infos=None):
        """
        Send commnad "killall iperf" to abort the traffics generated by iperf.

        server_tg_infos, client_tg_infos:
        They are generate by function createAllTgInfos(), the format of server_tg_infos and client_tg_infos is like this:
        {'mgmt_addr': '<redacted-ip>', 'init_script': '', 'name': 'sel-tga', 'role': 'tgcli', 'login': 'root', 'password': lab_credentials.get('root_password'),
         'id': 525L, 'tgsess': <session.Traffic_Generator object at 0x93b78ec>}
        """
        for tgs in [server_tg_infos, client_tg_infos]:
            tgs['tgsess'].execute("pkill iperf")
            time.sleep(1)

    def tearDown(self):
        try:
            pingAbort(src_tg=self.tgs2[0])
            pingAbort(src_tg=self.tgs[0])
            self.spsessions2.execute("active-flows reset-all")
            self.spsessions1.execute("active-flows reset-all")
            abortSendTrafficsByTcpPerf(self.tgs[0], self.tgs2[0])
            self.abortSendTrafficsByIperf(server_tg_infos=self.tgs[0], client_tg_infos=self.tgs2[0])
            clearAllTgInfos(self.tgses)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

