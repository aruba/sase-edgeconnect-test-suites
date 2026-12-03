
If Netskope tunnels are not Up after configuration, It can be because of stray configs on the
Netskope Cloud left behind on the cloud when cleanup is not  handled properly.

Generally Failed messages can be seen in The audit log. With appropriate Description.

Steps to Remove Stary configs on the Netskope Cloud

============================
1. Cleanup sequence
============================

  > Remove Netskope Association
  > Remove the appliance from the Orchestrator
  > It will be seen under Discovered appliances
  > Approve & add it again
  > Now the same appliance will get a new nePk Number
  > Locations will get Craeted fine now


Netskope Subscription:
Token Name: <acct_name>
Token Key : ''
Domain: <redacted-domain>
Polling Interval : 2

Steps to clear stray configs:
Remove the Netskope association on the Orchestrator, Make sure all tunnels are deleted on GMS

1. Login to Netskope Portal
2. https:<IP_ADDRESS>/admin/login
3. <redacted-email> <pwd>
4. Settings
5. Tools - REstApiv2
6. Click on API Documentation
7. Search for "steering" ,
8. Under section "Steering"
8. Look for GET /api/v2/ipsec/tunnels - Tryit out
9. Use filter Options POP - Enter SFO1 or LAX1
9. Click on the Lock symbol to Authenticate
 paste Your Token Key "<tokenkey>" and Authorize
11. Execute the Restapi
12. Search with Hostname or Orch uuid in the response
13. Get the Stray tunnel id Like "1140"
14. Use this ID in the Delete API "api1/v2/stering/ipsec/tunnles/{id} and
    delete the unwanted tunnel

*****
BOTH TC1 & TC2 forms the setup to run any other testcases



