"""
Enhanced knowledge base with curated Atlan-specific content for better RAG responses.
"""

from typing import List
from models.data_models import Document

def get_enhanced_knowledge_base() -> List[Document]:
    """
    Get a curated knowledge base with helpful Atlan-specific content.
    
    Returns:
        List of documents with detailed, actionable content
    """
    documents = []
    
    # Snowflake Connection Guide
    documents.append(Document(
        content="""
        # Connecting Snowflake to Atlan

        To connect Snowflake to Atlan, you need to:

        ## Prerequisites
        1. Snowflake account with SYSADMIN or ACCOUNTADMIN privileges
        2. Network access between Atlan and your Snowflake instance
        3. Required Snowflake permissions for the service account

        ## Required Permissions
        The Snowflake user connecting to Atlan needs these permissions:
        - USAGE on the warehouse
        - USAGE on the database(s) you want to catalog
        - USAGE on the schema(s) you want to catalog
        - SELECT on tables/views you want to profile
        - SHOW on database, schema, table, and view objects

        ## Connection Steps
        1. In Atlan, go to Admin → Connectors
        2. Select "Snowflake" from available connectors
        3. Provide connection details:
           - Account URL (e.g., mycompany.snowflakecomputing.com)
           - Username and password (or key-pair authentication)
           - Warehouse name
           - Database name(s) to catalog
           - Role (recommended: dedicated service role)
        4. Test the connection
        5. Configure crawling schedule
        6. Save and run initial crawl

        ## Troubleshooting
        - Connection timeout: Check network connectivity and firewall rules
        - Permission denied: Verify the user has required Snowflake permissions
        - SSL errors: Ensure proper SSL configuration in Snowflake

        ## Best Practices
        - Use a dedicated service account for Atlan connections
        - Grant minimal required permissions
        - Use role-based access control
        - Set up regular crawling schedules
        """,
        url="https://docs.atlan.com/connectors/snowflake/setup",
        title="Snowflake Connection Setup Guide",
        section="Connectors",
        metadata={"type": "setup_guide", "connector": "snowflake"}
    ))
    
    # Lineage Documentation
    documents.append(Document(
        content="""
        # Data Lineage in Atlan

        ## Automatic Lineage Capture
        Atlan automatically captures lineage from several sources:

        ### Supported Tools for Auto-Lineage:
        1. **dbt**: Column-level lineage from dbt models, seeds, and snapshots
        2. **Tableau**: Workbook and dashboard lineage to data sources
        3. **Power BI**: Report and dashboard lineage
        4. **Looker**: Dashboard and explore lineage
        5. **SQL-based tools**: Query log analysis for lineage discovery

        ### Connectors with Built-in Lineage:
        - **Snowflake**: Table-to-table lineage from query history
        - **BigQuery**: Automatic lineage from job metadata
        - **Databricks**: Spark job lineage capture
        - **Redshift**: Query-based lineage extraction

        ## Manual Lineage
        You can also manually add lineage relationships:
        1. Navigate to any asset page
        2. Click "Lineage" tab
        3. Use "Add Upstream" or "Add Downstream" buttons
        4. Search and select related assets

        ## Viewing Lineage
        - **Table Level**: Shows which tables feed into or are derived from current table
        - **Column Level**: Shows column-to-column relationships (where available)
        - **Process Level**: Shows transformation logic and intermediate steps

        ## Lineage Export
        To export lineage diagrams:
        1. Open the lineage view for your asset
        2. Use the "Export" button in the top-right
        3. Choose format: PNG, PDF, or SVG
        4. Select scope: immediate, 2-hops, or full lineage

        ## API Access
        Lineage data is available via REST API:
        - GET /api/meta/lineage/{guid}
        - Supports upstream, downstream, and both directions
        - Can specify depth levels
        """,
        url="https://docs.atlan.com/lineage/overview",
        title="Data Lineage Guide",
        section="Lineage",
        metadata={"type": "feature_guide", "feature": "lineage"}
    ))
    
    # API and SDK Guide
    documents.append(Document(
        content="""
        # Atlan API and SDK Usage

        ## REST API Basics
        Base URL: https://your-tenant.atlan.com/api
        Authentication: Bearer token or API key

        ### Common API Endpoints:
        - GET /api/meta/entity/guid/{guid} - Get asset by GUID
        - POST /api/meta/entity/bulk - Bulk operations
        - GET /api/meta/search/basic - Basic search
        - GET /api/meta/lineage/{guid} - Get lineage
        - POST /api/meta/entity - Create/update assets

        ### Authentication Methods:
        1. **API Key**: Add to request headers as "Authorization: Bearer {api_key}"
        2. **OAuth**: Standard OAuth 2.0 flow for user authentication
        3. **Service Account**: For server-to-server communication

        ## Python SDK
        Installation: pip install pyatlan

        ### Basic Usage:
        ```python
        from pyatlan.client.atlan import AtlanClient
        
        client = AtlanClient(base_url="https://your-tenant.atlan.com", 
                           api_token="your-api-key")
        
        # Search for assets
        results = client.asset.search("table_name")
        
        # Get asset by GUID
        asset = client.asset.get_by_guid("guid-here")
        
        # Update asset
        asset.description = "Updated description"
        client.asset.save(asset)
        ```

        ### Creating Custom Assets:
        ```python
        from pyatlan.model.assets import Table
        
        table = Table.creator(
            name="my_table",
            database_qualified_name="db.schema",
            connection_qualified_name="connection_qn"
        )
        
        response = client.asset.save(table)
        ```

        ## Webhooks
        Set up webhooks to receive real-time notifications:
        1. Go to Admin → Integrations → Webhooks
        2. Create new webhook with target URL
        3. Select events: asset created, updated, deleted
        4. Configure authentication if needed
        5. Test webhook delivery

        ### Webhook Events:
        - ENTITY_CREATE: New asset created
        - ENTITY_UPDATE: Asset modified
        - ENTITY_DELETE: Asset removed
        - CLASSIFICATION_ADD: Tag/classification added
        
        ## Rate Limits
        - Standard: 1000 requests per hour
        - Bulk operations: 100 per hour
        - Use pagination for large result sets
        """,
        url="https://developer.atlan.com/rest-api/overview",
        title="API and SDK Guide",
        section="API/SDK",
        metadata={"type": "developer_guide", "feature": "api"}
    ))
    
    # SSO Setup Guide
    documents.append(Document(
        content="""
        # Single Sign-On (SSO) Setup in Atlan

        ## SAML Configuration
        Atlan supports SAML 2.0 for SSO integration.

        ### Supported Identity Providers:
        - Okta
        - Azure Active Directory (Azure AD)
        - Google Workspace
        - Active Directory Federation Services (ADFS)
        - OneLogin
        - Auth0

        ### SAML Setup Steps:
        1. **In Atlan Admin Panel:**
           - Go to Admin → Authentication → SAML
           - Note the ACS URL and Entity ID for your IdP
           - Upload or paste IdP metadata

        2. **In Your Identity Provider:**
           - Create new SAML application
           - Set ACS URL: https://your-tenant.atlan.com/auth/saml/callback
           - Set Entity ID: https://your-tenant.atlan.com
           - Configure attribute mappings:
             - email → Email
             - name → DisplayName
             - groups → Groups (optional)

        3. **Group Mapping (Optional):**
           - Map IdP groups to Atlan teams
           - Users automatically assigned to teams based on group membership
           - Configure in Admin → Teams → SAML Group Mapping

        ### Testing SSO:
        1. Enable "Test Mode" before going live
        2. Test with a single user account
        3. Verify user creation and group assignment
        4. Check access to appropriate workspaces

        ## Active Directory Integration
        For on-premise AD:
        1. Set up ADFS as SAML provider
        2. Configure claims mapping
        3. Set up group-based access control

        ## Troubleshooting Common Issues:
        - **User not created**: Check attribute mapping
        - **Wrong groups assigned**: Verify group claim configuration
        - **Login loop**: Check ACS URL configuration
        - **Permission denied**: Verify user has access to Atlan workspace

        ## Best Practices:
        - Use groups for access control, not individual users
        - Set up automatic user provisioning
        - Configure session timeout appropriately
        - Use test environment before production rollout
        """,
        url="https://docs.atlan.com/administration/sso/saml",
        title="SSO Configuration Guide",
        section="SSO",
        metadata={"type": "admin_guide", "feature": "sso"}
    ))
    
    # Business Glossary Guide
    documents.append(Document(
        content="""
        # Business Glossary Management

        ## Creating Glossary Terms
        1. Navigate to Govern → Glossary
        2. Click "New Term" button
        3. Provide term details:
           - Name and definition
           - Synonyms and abbreviations
           - Categories and hierarchies
           - Related terms
           - Stakeholders (stewards, owners)

        ## Bulk Import
        For large glossaries:
        1. Download CSV template from Glossary page
        2. Fill in term details:
           - Required: Name, Definition
           - Optional: Category, Synonyms, Related Terms
        3. Upload CSV file
        4. Review and approve import

        ### CSV Format Example:
        ```
        Name,Definition,Category,Synonyms
        Customer,"Individual who purchases products",Business,"Client,Buyer"
        Revenue,"Total income from sales",Finance,"Income,Sales"
        ```

        ## Term Linking
        Link glossary terms to data assets:
        1. **Manual Linking:**
           - Go to asset page
           - Click "Meanings" section
           - Search and select glossary terms
           
        2. **Bulk Linking via API:**
        ```python
        from pyatlan.client.atlan import AtlanClient
        
        client = AtlanClient()
        
        # Link term to multiple assets
        term_guid = "glossary-term-guid"
        asset_guids = ["asset-1", "asset-2", "asset-3"]
        
        for asset_guid in asset_guids:
            client.asset.add_meaning(asset_guid, term_guid)
        ```

        ## Governance Workflow
        1. **Term Proposal**: Users can suggest new terms
        2. **Review Process**: Data stewards review and approve
        3. **Publication**: Approved terms become available
        4. **Maintenance**: Regular review and updates

        ## Best Practices
        - Use clear, business-friendly definitions
        - Establish consistent naming conventions
        - Include examples and context
        - Assign term owners and stewards
        - Regular glossary maintenance and updates
        - Link terms to relevant data assets
        """,
        url="https://docs.atlan.com/govern/glossary/overview",
        title="Business Glossary Guide",
        section="Glossary",
        metadata={"type": "governance_guide", "feature": "glossary"}
    ))
    
    return documents