# MBTA Red Line V3 API data dictionary

The December 14, 2026 extract uses MBTA's `line-Red` grouping, which contains the `Red` subway route and 42 designated replacement shuttle routes. Mattapan service has its own API line, `line-Mattapan`. At shared stations, the API can return stops or facilities that also serve other routes. The schedule queries span December 4, 2026 through April 3, 2027. The archive contains 899,384 rows across 116 service dates. The API returned no schedules for December 6–10, and all returned schedule rows have `Red` as the primary route. Vehicles, predictions, alerts, stop events, and live facility data reflect the API responses during the collection window. [Project V3 API schema](V3_API_Schema.md) · [MBTA V3 API reference](https://api-v3.mbta.com/docs/swagger/index.html)

The API returned zero trip-level transfers and zero live facility records for the queried IDs. It rejected the trip occupancy include and returned HTTP 404 for the standalone agency and occupancy endpoints. Vehicle and train-car occupancy fields are available in `vehicles.json`. Two trip IDs referenced by the live feeds could not be resolved to trip records and are listed in the manifest.

## Files and record structure

| File in `Data/Red Line` | What it contains |
| --- | --- |
| `manifest.json` | Collection timing, scope, record counts, service dates, and API coverage checks. |
| `line.json` | The Red Line grouping with its member routes. |
| `routes.json` | Subway and replacement shuttle routes, with route patterns and the line grouping. |
| `route_patterns.json` | Stop patterns with their representative trips, stops, and shapes. |
| `stops.json` | Route stops and related station records, such as platforms, entrances, connecting stops, and station nodes. |
| `facilities.json` | Facilities associated with the returned stops, including elevators, escalators, and parking facilities. |
| `live_facilities.json` | Live facility records returned for those facility IDs. |
| `services.json` | Service calendars and date exceptions. |
| `trips.json` | Trip definitions with related route, pattern, shape, service, and transfer records where available. |
| `shapes.json` | Encoded route paths. |
| `schedules.jsonl.gz` | Gzip-compressed UTF-8 JSON Lines. Each row contains a `service_date` in `YYYY-MM-DD` format and a `resource` containing one API schedule record. |
| `predictions.json` | Real-time predictions and any schedules or alerts returned with them. |
| `vehicles.json` | Vehicle positions, operating status, and available occupancy information. |
| `stop_events.json` | Actual arrivals and departures retained by the API during collection. |
| `alerts.json` | Active and upcoming alerts associated with the routes, stops, or facilities. |
| `transfers.json` | Trip-level transfer rules returned by the API. |

JSON files use a consolidated JSON:API envelope. `data` contains primary resources, `included` contains related resources supplied by the API, and `jsonapi.version` identifies the envelope format. Pagination links are omitted from the consolidated files. A resource's `type` and `id` together identify it across files. `attributes` contains the fields defined below, `relationships` links to other resources, and `links.self` is the resource's API path when supplied. Relationship `data` contains one `{type, id}` reference, an array of references, or `null`. A reference may point to a record in another file or an ID the API exposes only as linkage. [JSON:API format](https://jsonapi.org/format/)

Dates are `YYYY-MM-DD`. Timestamps retain their API-supplied UTC offsets. The MBTA service date groups trips that start before 3 a.m. with the previous day. Schedule IDs can repeat across service dates, so use `service_date` with `resource.id` as the archive key. Use `trip` plus `stop_sequence` to order a trip's stops. Sequence values can have gaps. A `null` field has no supplied value or does not apply to the record. [MBTA V3 API reference](https://api-v3.mbta.com/docs/swagger/index.html)

### Manifest fields

| Field | Meaning |
| --- | --- |
| `api_base_url` | Host used for collection. |
| `line_id`, `route_ids` | MBTA line ID and the route IDs belonging to it. |
| `red_station_count` | Number of stations returned for the `Red` subway route. |
| `started_at`, `finished_at` | UTC timestamps for the start and end of the full extraction. |
| `realtime_requests_started_at`, `realtime_requests_finished_at` | UTC bounds for the initial live queries. |
| `supplement_started_at`, `supplement_realtime_finished_at` | UTC bounds for the follow-up checks of shuttle stops, facilities, and alerts. |
| `files` | Per-file counts keyed by filename. |
| `files.*.records` | Number of primary resources or schedule rows. |
| `files.*.included_by_type` | Counts of embedded resources by their JSON:API type. |
| `files.*.records_by_service_date` | Schedule row counts for each service date, keyed by date. |
| `schedule_recheck_added_records_by_service_date` | Additional schedule rows found using the subway-only filter, keyed by service date. |
| `transfers_from_trip_ids_queried` | Number of trip IDs checked for outgoing transfer rules. |
| `unresolved_trip_ids`, `unresolved_stop_ids` | IDs referenced by the schedules or live feeds that could not be resolved to records in the corresponding extracts. |
| `endpoint_checks` | Results from probing agency and occupancy support. Error details come from the API. |

### Relationship fields

| Resource | Relationships in the extract |
| --- | --- |
| `line` | `routes` lists the member routes. |
| `route` | `line` is the route's grouping, `route_patterns` lists its service patterns, and `agency` identifies the operator. |
| `route_pattern` | `route` is the pattern's route, and `representative_trip` is a trip that illustrates its stop pattern. |
| `trip` | `route`, `route_pattern`, `service`, and `shape` link to the associated route, pattern, calendar, and path. `stops` lists served stops when supplied, and `from_trip_transfers` points to transfer rules starting from the trip. |
| `stop` | `parent_station` links to the enclosing station, `child_stops` lists locations inside a station, `connecting_stops` lists stops connected for transfers, `facilities` lists station amenities, `route` identifies the route context, and `zone` identifies an associated fare zone. |
| `schedule` | `trip`, `stop`, and `route` link to the planned call. `added_routes` lists additional routes under which the call also counts. |
| `prediction` | `trip`, `stop`, and `route` identify the predicted call. `vehicle` links to the equipment, `schedule` to the planned call, and `alerts` to related service alerts. |
| `vehicle`, `stop_event` | `route` and `trip` identify the service. For a `vehicle`, `stop` is the current or next stop. For a `stop_event`, `stop` is where the event happened and `vehicle` identifies the equipment. |
| `alert` | `routes`, `stops`, `trips`, and `facilities` identify affected resources. Use `informed_entity` to determine which restrictions apply together. |
| `facility`, `live_facility` | `stop` locates a facility. A live facility's `facility` relationship identifies the corresponding static facility. |
| `transfer` | `from_trip`, `from_stop`, `to_trip`, and `to_stop` describe the origin and destination sides of a transfer rule. |

## Line and route

| Attribute | Type | Meaning |
| --- | --- | --- |
| `long_name` | String | Full public name. |
| `short_name` | String | Short public label. The API can return an empty string. |
| `color` | String | Six-digit hexadecimal background or service color without a leading `#`. |
| `text_color` | String | Six-digit hexadecimal text color for display against `color`. |
| `sort_order` | Integer | Display ordering rank. Lower values appear first. |
| `description` | String | Route classification or public description. |
| `direction_names` | String array | Direction labels indexed by `direction_id`. On `Red`, `0` is South and `1` is North. |
| `direction_destinations` | String array | Usual destination labels indexed by `direction_id`. On `Red`, these are Ashmont/Braintree and Alewife, respectively. |
| `fare_class` | String | Fare category used for the route. |
| `listed_route` | Boolean | Whether the route is designated for display in public route lists. |
| `type` | Integer | GTFS mode. `0` light rail, `1` heavy rail, `2` commuter rail, `3` bus, `4` ferry. This is distinct from the resource-level `type` string. |

The first five fields apply to both `line` and `route`. The remaining fields apply to `route`. Direction meanings are specific to each route, including the shuttle routes.

## Route pattern

| Attribute | Type | Meaning |
| --- | --- | --- |
| `name` | String | Public label describing where trips on this pattern run. |
| `direction_id` | Integer | `0` or `1`, using the parent route's direction definitions. |
| `canonical` | Boolean | Whether this is a default stop pattern for its route and direction. Branches can each have a canonical pattern. |
| `typicality` | Integer | Pattern classification. `0` undefined, `1` typical, `2` deviation, `3` highly atypical, `4` diversion, `5` canonical pattern. |
| `time_desc` | String | Public description of when this pattern operates, when available. |
| `sort_order` | Integer | Display rank for ordering patterns. |

## Trip

| Attribute | Type | Meaning |
| --- | --- | --- |
| `name` | String | Short public trip name or number, when assigned. |
| `headsign` | String | Destination or service text displayed for the trip. |
| `direction_id` | Integer | Direction index on the trip's route. |
| `block_id` | String | Identifier for a series of trips scheduled to use the same vehicle. |
| `wheelchair_accessible` | Integer | `0` unknown, `1` accessible, `2` inaccessible. Check the boarding stop's accessibility as well. |
| `bikes_allowed` | Integer | `0` unknown, `1` the vehicle can carry a bicycle, `2` bicycles prohibited on the trip. |
| `revenue` | String | `REVENUE` denotes passenger service. `NON_REVENUE` denotes a trip closed to passengers. Swagger calls this field `revenue_status`. |

## Shape

| Attribute | Type | Meaning |
| --- | --- | --- |
| `polyline` | String | Encoded sequence of latitude and longitude points tracing the trip path. |

The coordinates are compressed using the [Encoded Polyline Algorithm](https://developers.google.com/maps/documentation/utilities/polylinealgorithm).

## Service

| Attribute | Type | Meaning |
| --- | --- | --- |
| `description` | String | Public description of the service calendar. |
| `schedule_name` | String | Display name for when this schedule applies. |
| `schedule_type` | String | Schedule category such as `Weekday`, `Saturday`, `Sunday`, `Weekend`, or `Other`. |
| `schedule_typicality` | Integer | `0` undefined, `1` typical, `2` supplemental, `3` reduced holiday service, `4` major planned change, `5` major atypical reduction, `6` canonical pattern calendar. |
| `start_date` | Date | First date in the service calendar's base range. |
| `end_date` | Date | Last date in the service calendar's base range. |
| `valid_days` | Integer array | Regular operating weekdays inside the date range, numbered Monday `1` through Sunday `7`. |
| `added_dates` | Date array | Dates when the service operates as an exception to the base calendar. |
| `added_dates_notes` | Array of strings or nulls | Notes in the same order as `added_dates`. |
| `removed_dates` | Date array | Dates when the service is removed from the base calendar. |
| `removed_dates_notes` | Array of strings or nulls | Notes in the same order as `removed_dates`. |
| `rating_description` | String | Public name for the service change period or season. |
| `rating_start_date` | Date | Start of that service change period. |
| `rating_end_date` | Date | End of that service change period. |

## Stop

| Attribute | Type | Meaning |
| --- | --- | --- |
| `name` | String | Public name of the station, platform, or other stop location. |
| `description` | String | Additional identifying text for the location. |
| `latitude` | Number | WGS 84 latitude in decimal degrees. |
| `longitude` | Number | WGS 84 longitude in decimal degrees. |
| `address` | String | Street address when supplied. |
| `municipality` | String | City or town containing the location. |
| `on_street` | String | Street where the stop is located. |
| `at_street` | String | Nearby intersecting street. |
| `platform_code` | String | Public platform or track code. |
| `platform_name` | String | Public platform label, which may indicate service direction. |
| `location_type` | Integer | `0` stop or platform, `1` station, `2` entrance or exit, `3` station pathway node, `4` boarding area. |
| `wheelchair_boarding` | Integer | `0` unknown, `1` wheelchair-accessible with a compatible trip, `2` inaccessible. |
| `vehicle_type` | Integer | GTFS mode of vehicles serving the stop, using the same codes as route `type`. |

## Schedule

| Attribute | Type | Meaning |
| --- | --- | --- |
| `arrival_time` | Timestamp | Planned time the vehicle reaches the stop. |
| `departure_time` | Timestamp | Planned time the vehicle leaves the stop. |
| `direction_id` | Integer | Direction index on the route. |
| `stop_sequence` | Integer | Stop's order along the trip. |
| `stop_headsign` | String | Destination sign text for this stop when the schedule supplies an override. |
| `pickup_type` | Integer | Boarding rule. `0` regular, `1` prohibited, `2` contact the agency, `3` coordinate with the driver. |
| `drop_off_type` | Integer | Alighting rule using the same four codes as `pickup_type`. |
| `timepoint` | Boolean | `true` for an exact scheduled time, `false` for an approximate time. |

## Prediction

| Attribute | Type | Meaning |
| --- | --- | --- |
| `arrival_time` | Timestamp | Latest predicted time the vehicle will arrive. |
| `departure_time` | Timestamp | Latest predicted time the vehicle will depart. |
| `arrival_uncertainty` | Integer | Feed-provided arrival uncertainty in seconds, when available. |
| `departure_uncertainty` | Integer | Feed-provided departure uncertainty in seconds, when available. |
| `direction_id` | Integer | Direction index on the route. |
| `stop_sequence` | Integer | Stop's order along the trip. |
| `status` | String | Optional rider-facing status supplied with the prediction. |
| `schedule_relationship` | String | How the prediction relates to the schedule. `ADDED` extra trip, `CANCELLED` canceled trip, `NO_DATA` real-time data unavailable, `SKIPPED` stop bypassed, `UNSCHEDULED` trip without a schedule. `null` indicates scheduled service. |
| `last_trip` | Boolean | Whether this is a prediction for the final trip before service ends. |
| `revenue` | String | Whether the trip accepts passengers. Uses the trip revenue codes. |
| `trip_headsign` | String | Prediction-specific destination sign text when it differs from the trip's usual headsign. |
| `update_type` | String | `MID_TRIP` for the current trip, `AT_TERMINAL` for a trip awaiting departure, `REVERSE_TRIP` for an upcoming trip predicted while the vehicle is completing an earlier trip. |

## Vehicle

| Attribute | Type | Meaning |
| --- | --- | --- |
| `label` | String | Public or operating label for the vehicle. |
| `latitude` | Number | Current or last reported WGS 84 latitude in decimal degrees. |
| `longitude` | Number | Current or last reported WGS 84 longitude in decimal degrees. |
| `bearing` | Number | Heading in degrees clockwise from true north. |
| `speed` | Number | Reported speed in meters per second. |
| `direction_id` | Integer | Direction index on the route being operated. |
| `current_status` | String | `IN_TRANSIT_TO` traveling toward the stop, `INCOMING_AT` approaching it, `STOPPED_AT` stopped there. |
| `current_stop_sequence` | Integer | Sequence number of the current or next stop, interpreted with `current_status`. |
| `revenue` | String | Whether the vehicle is accepting passengers. Uses the trip revenue codes. |
| `occupancy_status` | String | Vehicle-level crowding category, such as `MANY_SEATS_AVAILABLE`, `FEW_SEATS_AVAILABLE`, `FULL`, or `NO_DATA_AVAILABLE`. |
| `carriages` | Object array | Passenger crowding details for individual train cars. |
| `carriages[].label` | String | Identifier of the train car. |
| `carriages[].occupancy_status` | String | Car-level crowding category, which can also describe standing room or boarding availability. |
| `carriages[].occupancy_percentage` | Integer | Estimated percentage of the car's passenger capacity in use. |
| `updated_at` | Timestamp | When the reporting feed last updated the vehicle. |

## Stop event

| Attribute | Type | Meaning |
| --- | --- | --- |
| `arrived` | Timestamp | When the vehicle actually arrived. May be `null` for the first stop. |
| `departed` | Timestamp | When the vehicle actually departed. May be `null` at the last stop or before departure. |
| `start_date` | Date | Service date on which the trip started. |
| `stop_sequence` | Integer | Stop's order along the trip. |
| `direction_id` | Integer | Direction index on the route. |
| `revenue` | String | Whether the trip was operating in passenger service. Uses the trip revenue codes. |

The live response provides the `route`, `stop`, `trip`, and `vehicle` IDs as relationships. The API returns a rolling set of events.

## Alert

| Attribute | Type | Meaning |
| --- | --- | --- |
| `header` | String | Public alert headline. |
| `short_header` | String | Short version of the headline. |
| `description` | String | Detailed public text about the issue. |
| `banner` | String | Prominent public message when a banner is supplied. |
| `service_effect` | String | Public summary of the affected service and the impact. |
| `timeframe` | String | Public summary of when the alert applies. |
| `effect` | String | Machine-readable rider impact, such as `DELAY`, `SHUTTLE`, or `ELEVATOR_CLOSURE`. |
| `cause` | String | Machine-readable reason for the issue, such as `SIGNAL_PROBLEM` or `MAINTENANCE`. |
| `severity` | Integer | Impact rating from `0` (lowest) to `10` (highest). |
| `lifecycle` | String | Status of the alert. Values include `NEW`, `ONGOING`, `ONGOING_UPCOMING`, and `UPCOMING`. |
| `duration_certainty` | String | Certainty of the end time. `KNOWN`, `ESTIMATED`, or `UNKNOWN`. |
| `active_period` | Object array | Time windows in which the alert applies. |
| `active_period[].start` | Timestamp | Start of the alert window. |
| `active_period[].end` | Timestamp | End of the alert window, or `null` for an open-ended period. |
| `informed_entity` | Object array | Affected groups of resources and passenger activities. Fields present within a single object apply together. |
| `informed_entity[].route` | String | Affected route ID. |
| `informed_entity[].route_type` | Integer | Affected GTFS transport mode using route `type` codes. |
| `informed_entity[].stop` | String | Affected stop or station ID. |
| `informed_entity[].trip` | String | Affected trip ID. |
| `informed_entity[].facility` | String | Affected facility ID. |
| `informed_entity[].direction_id` | Integer | Affected direction index on the route. |
| `informed_entity[].activities` | String array | Affected rider activities, such as `BOARD`, `EXIT`, `RIDE`, or `USING_WHEELCHAIR`. |
| `url` | String | Link to additional alert information. |
| `image` | String | URL of the image supplied with the alert. |
| `image_alternative_text` | String | Accessible description of the supplied image. |
| `created_at` | Timestamp | When the alert was created. |
| `updated_at` | Timestamp | When the alert was last edited. |
| `closed_timestamp` | Timestamp | When the alert was closed, when applicable. |
| `last_push_notification_timestamp` | Timestamp | Most recent change that triggered a push notification. |
| `reminder_times` | Timestamp array | Planned times for alert reminder notifications. |

## Facility and live facility

| Attribute | Type | Meaning |
| --- | --- | --- |
| `long_name` | String | Full facility name or description. |
| `short_name` | String | Short facility label or identifier. |
| `type` | String | Facility category such as `ELEVATOR`, `ESCALATOR`, `PARKING_AREA`, or `BIKE_STORAGE`. |
| `latitude` | Number | Facility latitude in decimal degrees. |
| `longitude` | Number | Facility longitude in decimal degrees. |
| `properties` | Object array | Details that depend on facility type. Live facility properties can hold time-varying information. |
| `properties[].name` | String | Name identifying the individual property. |
| `properties[].value` | String or integer | Value of that property. Its meaning and units depend on `name`. |
| `updated_at` | Timestamp | When the API last updated the live facility data. |

Live facilities use `properties` and `updated_at` and share an ID with the corresponding facility. The names below occur in the extracted facility `properties` arrays. Values retain the types and codes supplied by the API. [MBTA GTFS facility property documentation](https://github.com/mbta/gtfs-documentation/blob/master/reference/gtfs.md#facilities_propertiestxt)

| Property name | Meaning |
| --- | --- |
| `address` | Street address of the facility. |
| `alternate-service-text` | Instructions for using an alternative when this facility is unavailable. |
| `attended` | Coded indicator for whether the facility is staffed. |
| `capacity` | Total number of spaces in the facility. |
| `capacity-accessible` | Number of spaces designated as accessible. |
| `car-sharing` | Car-share provider available at the facility. |
| `contact` | Organization to contact about the facility. |
| `contact-phone` | Phone number for inquiries. |
| `contact-url` | Website for inquiries or additional facility information. |
| `direction` | Direction of travel provided by the amenity, such as `up` or `down`. |
| `dispenses` | Item or product available from the facility, such as fare media. |
| `enclosed` | Coded indicator for whether the facility is enclosed. |
| `excludes-stop` | Child stop ID that the facility does not serve, even though it is linked to the parent station. |
| `fee-daily` | Published daily fee or text describing how it varies. |
| `fee-monthly` | Published monthly fee or note about monthly passes. |
| `municipality` | City or town where the facility is located. |
| `note` | Additional information, such as hours or instructions. A facility can have multiple notes. |
| `operator` | Organization that runs the facility. |
| `overnight-allowed` | Overnight parking policy, including snow-related qualifications when supplied. |
| `owner` | Organization or ownership category for the facility. |
| `payment-app` | Name of the app accepted for payment. |
| `payment-app-id` | Location identifier used by the payment app. |
| `payment-app-url` | Website for the accepted payment app. |
| `payment-form-accepted` | Accepted payment method, such as cash or card. |
| `secured` | Coded indicator for whether the facility is secured. |
| `weekday-typical-utilization` | Typical weekday utilization as a percentage of capacity. |

## Transfer

| Attribute | Type | Meaning |
| --- | --- | --- |
| `transfer_type` | Integer | Rule for a transfer. `0` recommended, `1` timed, `2` minimum time required, `3` unavailable, `4` stay on the same vehicle, `5` leave the vehicle and reboard. |
| `min_transfer_time` | Integer | Minimum total time in seconds, including walking time and any suggested buffer. |
| `min_walk_time` | Integer | Minimum walking time in seconds. |
| `min_wheelchair_time` | Integer | Minimum time in seconds to make the transfer by wheelchair, when available. |
| `suggested_buffer_time` | Integer | Recommended time allowance in seconds in addition to walking time. |
| `wheelchair_transfer` | Integer | `0` unknown, `1` accessible, `2` inaccessible. |
