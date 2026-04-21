from locallib.picarrodb import *
def reports_view_by_report_name(report_table):
    # Start building the query
    query = f"""
    SELECT 
        customer_shortname AS "CustomerName",
        rp_id AS "ReportId",
        rp_name AS "ReportName",
        rp_title AS "ReportTitle",
        rp_date AS "ReportDate",
        rp_time AS "ReportTime",
        rp_percentcoverageassets AS "ReportPercentCoverageAssets",
        lisa_count AS "LisaCount",
        rp_label_final AS "ReportLabelFinal",
        rp_label_other AS "ReportLabelOther",
        bo_mode AS "BoundaryMode",
        bo_name AS "BoundaryName",
        bo_type AS "BoundaryType",
        bo_plant AS "BoundaryPlant",
        bo_subplant AS "BoundarySubplant",
        bo_region AS "BoundaryRegion",
        bo_subregion AS "BoundarySubRegion",
        bo_km_network AS "BoundaryKmNetwork"
    FROM dash.v_report 
    WHERE rp_name IN (SELECT ReportName FROM {report_table})
    """
    
    return query

def get_emission_sources_by_report_id(report_table):
    columns = [col.name for col in EmissionSource.columns if col.name != "Lisa"]
    columns = [col if col != 'Id' else 'Id as EmissionSourceId' for col in columns]
    columns = ', '.join(columns)
    query = f"""
    SELECT {columns} FROM EmissionSource WHERE 
    (EmissionSource.Disposition = 1 OR EmissionSource.Disposition = 3) AND
    ReportId IN (SELECT ReportId FROM {report_table})
    """
    return query

def get_boundaries(report_table):
    columns = [col.name for col in Boundary.columns]
    columns = [col if col != 'Id' else 'Id as BoundaryId' for col in columns]
    columns = ', '.join(columns)
    query = f"""
    SELECT {columns} FROM Boundary WHERE ReportId IN (SELECT ReportId FROM {report_table})
    """
    return query

def get_reports_info_by_report_id(report_id_table):
    query = f"""
    SELECT 
        C.Name AS CustomerName,
        CASE
            WHEN ReportType.Description = 'Compliance' THEN CONCAT('CR-', SUBSTRING(CONVERT(nvarchar(50), R.Id), 1, 6))
            WHEN ReportType.Description = 'Emissions' THEN CONCAT('ER-', SUBSTRING(CONVERT(nvarchar(50), R.Id), 1, 6))
            ELSE CONCAT('CR-', SUBSTRING(CONVERT(nvarchar(50), R.Id), 1, 6))
        END AS ReportName,
        R.Id AS ReportId,
        R.ReportTitle AS ReportTitle,
        L.Title AS Label,
        R.DateStarted AS ReportDate,
        RA.ExternalId AS BoundaryName,
        RAC.AssetLengthKM AS ReportAssetLengthKm,
        RC.PercentCoverageAssets AS ReportPercentCoverageAssets,
        RAC.AssetLengthKM * RC.PercentCoverageAssets AS AssetCoveredLengthKm,
        RAC.DistributionPipeCoveredKm,
        RAC.DistributionPipePercentCovered,
        RAC.ServicePipeKm,
        RAC.ServicePipeCoveredKm
    FROM
        Report R
    LEFT JOIN Customer C ON
        R.CustomerId = C.Id
    LEFT JOIN ReportLabel RL ON
        R.Id = RL.ReportId
    LEFT JOIN Label L ON
        RL.LabelId = L.Id
    LEFT JOIN ReportType ON
        R.ReportTypeId = ReportType.Id
    LEFT JOIN ReportArea RA ON R.Id = RA.ReportId
    LEFT JOIN ReportCompliance RC ON R.Id = RC.ReportId
    LEFT JOIN ReportAreaCovered RAC ON R.Id = RAC.ReportId
    WHERE
        R.Id IN (SELECT ReportId FROM {report_id_table})
    """
    return query
