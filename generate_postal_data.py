import csv
import os
import random

# Configuration
OUTPUT_DIR = "PostalData"
OUTPUT_FILE = "postal_distribution_data.csv"

# Parameters
TYPES = ["Letter", "SmallPackage"]
DISTANCES = [1, 100, 1000] # km
QUANTITIES = [10, 100, 500] # copies

def generate_data():
    # Ensure directory exists
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"Created directory: {OUTPUT_DIR}")

    file_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)
    
    headers = [
        "Type", "Distance_km", "Quantity", 
        "Avg_Delivery_Time_h", "Loss_Rate_Percent", 
        "Cost_Per_Unit_CNY", "Sorting_Time_h", "Transport_Time_h"
    ]

    data_rows = []

    for p_type in TYPES:
        for dist in DISTANCES:
            for qty in QUANTITIES:
                # 1. Base Logic for Costs and Time
                if p_type == "Letter":
                    base_cost = 1.2
                    base_sorting_time = 2.0 # hours
                    loss_rate_base = 0.5 # %
                    transport_speed_factor = 1.0 # Standard speed
                else: # SmallPackage
                    base_cost = 10.0
                    base_sorting_time = 4.0 # hours (more complex handling)
                    loss_rate_base = 0.1 # % (tracked)
                    transport_speed_factor = 0.8 # Usually faster logistics for packages

                # 2. Distance Impact
                if dist == 1:
                    transport_time_base = 2.0 # 2 hours for 1km (delivery mainly)
                    cost_dist_add = 0
                elif dist == 100:
                    transport_time_base = 12.0 # 12 hours
                    cost_dist_add = 2.0 if p_type == "SmallPackage" else 0
                else: # 1000km
                    transport_time_base = 48.0 # 48 hours
                    cost_dist_add = 10.0 if p_type == "SmallPackage" else 0.5

                # 3. Quantity Impact (Batch processing efficiency vs congestion)
                # Small impact on per-unit sorting time (efficiency gains) 
                # but let's assume slight congestion delay for simulation variety
                sorting_time_noise = random.uniform(-0.2, 0.2)
                sorting_time = base_sorting_time + (qty * 0.001) + sorting_time_noise
                
                # 4. Transport Time Calculation
                transport_time_noise = random.uniform(0.9, 1.1)
                transport_time = (transport_time_base * transport_speed_factor) * transport_time_noise
                
                # 5. Delivery Time (Sorting + Transport + Last Mile Delivery ~2h)
                last_mile_time = 2.0
                avg_delivery_time = sorting_time + transport_time + last_mile_time

                # 6. Cost Calculation
                cost_per_unit = base_cost + cost_dist_add
                
                # 7. Loss Rate
                # Distance increases risk slightly
                loss_rate = loss_rate_base + (dist * 0.0001)

                # Formatting
                row = [
                    p_type,
                    dist,
                    qty,
                    round(avg_delivery_time, 2),
                    round(loss_rate, 3),
                    round(cost_per_unit, 2),
                    round(sorting_time, 2),
                    round(transport_time, 2)
                ]
                data_rows.append(row)

    # Write to CSV
    with open(file_path, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(data_rows)

    print(f"Successfully generated data at: {file_path}")
    print(f"Total rows generated: {len(data_rows)}")

if __name__ == "__main__":
    generate_data()
