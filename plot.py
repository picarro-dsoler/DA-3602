import matplotlib.pyplot as plt
import contextily as ctx
import geopandas as gpd

def plot_map(report_gdf, column_to_plot, years, label):
    fig, axes = plt.subplots(3, 1, figsize=(10, 8), layout = 'constrained')
    for i, year in enumerate(years):
        gdf_to_plot = report_gdf[report_gdf['Year'] == year]

        # Find min and max for column_to_plot
        lisa_min = gdf_to_plot[column_to_plot].min()
        lisa_max = gdf_to_plot[column_to_plot].max()

        # Plot the base areas in light grey
        gdf_to_plot.plot(ax=axes[i], color='lightgrey', edgecolor='black', alpha=0.3)

        # Color the report areas by specified density, fixing vmin/vmax
        gdf_to_plot.plot(
            ax=axes[i],
            column=column_to_plot,
            cmap='coolwarm',
            alpha=0.8,
            legend=True,
            vmin=lisa_min,
            vmax=lisa_max,
            legend_kwds={'label': f"{label}"}
        )

        # Add a contextily basemap (OpenStreetMap)
        ctx.add_basemap(axes[i], source=ctx.providers.OpenStreetMap.Mapnik)

        # Add text in the upper left corner of the plot instead of a title
        axes[i].text(
            0.01, 0.98,
            f"{year}",
            transform=axes[i].transAxes,
            fontsize=12,
            verticalalignment='top',
            horizontalalignment='left',
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.7, edgecolor="none")
        )

        # Remove axis labels and ticks
        axes[i].set_xlabel("")
        axes[i].set_ylabel("")
        axes[i].set_axis_off()
        fig.suptitle(f"{column_to_plot} by Boundary Area")
    return fig
